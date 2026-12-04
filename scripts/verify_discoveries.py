"""Check official discovery links concurrently; reachability is not factual verification."""
import json
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
UA = "EXAM-PULSE-official-link-check/1.1"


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
    except (URLError, TimeoutError, OSError, ValueError) as exc:
        result["note"] = type(exc).__name__ + ": " + str(exc)[:180]
    return result


def main():
    path = ROOT / "data/discovery-queue.json"
    payload = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {"leads": []}
    checked = datetime.now(timezone.utc).isoformat()

    # Verify each unique official URL once, even when several discovery leads point to it.
    lead_items = {}
    unique_items = {}
    for lead in payload.get("leads", []):
        if lead.get("status") in {"rejected", "published"}:
            continue
        lead_id = lead["id"]
        lead_items[lead_id] = []
        for item in lead.get("detected_official_links", []):
            key = (item["source_id"], item["url"])
            lead_items[lead_id].append(key)
            unique_items.setdefault(key, item)

    results_by_key = {}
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
        results = [results_by_key[key] for key in lead_items.get(lead["id"], [])]
        lead["official_link_checks"] = results
        if lead.get("status") not in {"verified", "published", "rejected"}:
            lead["status"] = "needs_review" if not results or not any(x["reachable"] for x in results) else "official_link_reachable_review_required"

    payload["last_verification_check_at"] = checked
    payload["official_link_verification"] = {
        "unique_links_checked": len(unique_items),
        "reachable_links": sum(x.get("reachable", False) for x in results_by_key.values()),
        "failed_links": sum(not x.get("reachable", False) for x in results_by_key.values())
    }
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\\n", encoding="utf-8")
    print(f"Checked {len(unique_items)} unique official links concurrently; "
          f"{payload['official_link_verification']['reachable_links']} reachable. "
          "Source authenticity is not confused with vacancy eligibility.")


if __name__ == "__main__":
    main()
