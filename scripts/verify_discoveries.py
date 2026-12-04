"""Check official discovery links concurrently; reachability is not factual verification."""
import json
from concurrent.futures import ThreadPoolExecutor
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
        with urlopen(req, timeout=8) as response:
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
    pending = []
    for lead in payload.get("leads", []):
        if lead.get("status") in {"rejected", "published"}:
            continue
        for item in lead.get("detected_official_links", []):
            pending.append((lead["id"], item))
    with ThreadPoolExecutor(max_workers=16) as pool:
        futures = [(lead_id, pool.submit(check_link, item, checked)) for lead_id, item in pending]
        results_by_lead = {}
        for lead_id, future in futures:
            try:
                results_by_lead.setdefault(lead_id, []).append(future.result(timeout=10))
            except Exception as exc:
                results_by_lead.setdefault(lead_id, []).append({
                    "url": "", "source_id": "", "checked_at": checked, "reachable": False,
                    "http_status": None, "content_type": None, "note": "Check failed: " + type(exc).__name__
                })
    for lead in payload.get("leads", []):
        if lead.get("status") in {"rejected", "published"}:
            continue
        results = results_by_lead.get(lead["id"], [])
        lead["official_link_checks"] = results
        if lead.get("status") not in {"verified", "published", "rejected"}:
            lead["status"] = "needs_review" if not results or not any(x["reachable"] for x in results) else "official_link_reachable_review_required"
    payload["last_verification_check_at"] = checked
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\\n", encoding="utf-8")
    total = sum(len(x.get("official_link_checks", [])) for x in payload.get("leads", []))
    passed = sum(x.get("reachable", False) for lead in payload.get("leads", []) for x in lead.get("official_link_checks", []))
    print(f"Checked {total} official links concurrently; {passed} reachable. Source authenticity is not confused with vacancy eligibility.")
    

if __name__ == "__main__":
    main()
