"""Check official discovery links concurrently; reachability is not factual verification."""
import json
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlparse
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
UA = "EXAM-PULSE-official-link-check/1.2"
CACHE_MAX_AGE = timedelta(hours=24)


def check_link(item, checked):
    url = item["url"]
    result = {"url": url, "source_id": item["source_id"], "checked_at": checked,
              "reachable": False, "http_status": None, "content_type": None, "note": ""}
    try:
        req = Request(url, headers={"User-Agent": UA, "Range": "bytes=0-1023"})
        with urlopen(req, timeout=6) as response:
            final = response.geturl()
            host = (urlparse(final).hostname or "").lower()
            if urlparse(final).scheme != "https" or host != urlparse(url).hostname:
                raise ValueError("Redirect changed scheme or host; manual review required")
            result["http_status"] = response.status
            result["content_type"] = response.headers.get("Content-Type", "")
            result["reachable"] = 200 <= response.status < 400
            result["note"] = "Reachable official-domain link. Source authenticity is established by the official domain; details are taken from its notice."
    except HTTPError as exc:
        result["http_status"] = exc.code
        result["note"] = "Official endpoint returned an HTTP error."
    except Exception as exc:
        result["note"] = type(exc).__name__ + ": " + str(exc)[:180]
    return result


def is_recent_check(check, now=None, max_age=CACHE_MAX_AGE):
    """Reuse a reachability result for 24h; this is not a vacancy-content verification."""
    try:
        checked_at = datetime.fromisoformat(check["checked_at"])
        now = now or datetime.now(timezone.utc)
        if checked_at.tzinfo is None:
            checked_at = checked_at.replace(tzinfo=timezone.utc)
        return timedelta(0) <= now - checked_at < max_age
    except (KeyError, TypeError, ValueError):
        return False


def collect_link_checks(leads, now=None):
    """Return per-lead link keys, fresh cached results and URLs that need checking."""
    now = now or datetime.now(timezone.utc)
    lead_items = {}
    unique_items = {}
    cached_results = {}
    for lead in leads:
        if lead.get("status") in {"rejected", "published"}:
            continue
        lead_id = lead["id"]
        lead_items[lead_id] = []
        old_checks = {
            (item.get("source_id"), item.get("url")): item
            for item in lead.get("official_link_checks", [])
        }
        for item in lead.get("detected_official_links", []):
            key = (item["source_id"], item["url"])
            lead_items[lead_id].append(key)
            old = old_checks.get(key)
            if old and is_recent_check(old, now):
                cached_results.setdefault(key, old)
            else:
                unique_items.setdefault(key, item)
    # A recent result from any lead is sufficient for the same unique URL.
    for key in cached_results:
        unique_items.pop(key, None)
    return lead_items, unique_items, cached_results


def main():
    path = ROOT / "data/discovery-queue.json"
    payload = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {"leads": []}
    checked = datetime.now(timezone.utc).isoformat()
    now = datetime.fromisoformat(checked)

    lead_items, unique_items, results_by_key = collect_link_checks(payload.get("leads", []), now)
    cached_count = len(results_by_key)
    with ThreadPoolExecutor(max_workers=32) as pool:
        futures = {pool.submit(check_link, item, checked): key for key, item in unique_items.items()}
        for future in as_completed(futures):
            key = futures[future]
            try:
                results_by_key[key] = future.result()
            except Exception as exc:
                results_by_key[key] = {
                    "url": unique_items[key]["url"],
                    "source_id": key[0],
                    "checked_at": checked,
                    "reachable": False,
                    "http_status": None,
                    "content_type": None,
                    "note": "Check failed: " + type(exc).__name__
                }

    for lead in payload.get("leads", []):
        if lead.get("status") in {"rejected", "published"}:
            continue
        results = [results_by_key[key] for key in lead_items.get(lead["id"], []) if key in results_by_key]
        lead["official_link_checks"] = results
        if lead.get("status") not in {"verified", "published", "rejected"}:
            lead["status"] = "needs_review" if not results or not any(x["reachable"] for x in results) else "official_link_reachable_review_required"

    payload["last_verification_check_at"] = checked
    payload["official_link_verification"] = {
        "unique_links_checked": len(unique_items),
        "cached_links_reused": cached_count,
        "reachable_links": sum(x.get("reachable", False) for x in results_by_key.values()),
        "failed_links": sum(not x.get("reachable", False) for x in results_by_key.values())
    }
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Checked {len(unique_items)} new or stale official links; reused {len(cached_results)} fresh checks. "
          "Reachability is not vacancy-content verification.")


if __name__ == "__main__":
    main()
