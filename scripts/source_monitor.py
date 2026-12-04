"""Check official recruitment portals for reachability only; never infer or publish vacancies."""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
MAX_BYTES = 1_000_000

def host_allowed(url, domains):
    host = (urlparse(url).hostname or "").lower().rstrip(".")
    return bool(host) and any(host == d or host.endswith("." + d) for d in domains)

def check_source(source, opener=urlopen):
    checked_at = datetime.now(timezone.utc).isoformat()
    url = source.get("recruitment_url") or source.get("url") or ""
    domains = source.get("domain_allowlist", [])
    result = {"source_id": source.get("id"), "name": source.get("name"), "url": url,
              "checked_at": checked_at, "status": "error", "http_status": None,
              "content_sha256": None, "note": ""}
    if not host_allowed(url, domains):
        result["status"] = "blocked"
        result["note"] = "Configured URL is outside the official domain allowlist."
        return result
    request = Request(url, headers={"User-Agent": "EXAM-PULSE-SourceMonitor/1.0 (official portal reachability check)"})
    try:
        with opener(request, timeout=15) as response:
            final_url = response.geturl()
            result["http_status"] = getattr(response, "status", None) or response.getcode()
            if not host_allowed(final_url, domains):
                result["status"] = "blocked"
                result["note"] = "Redirect left the configured official domain allowlist."
                return result
            body = response.read(MAX_BYTES)
            result["content_sha256"] = hashlib.sha256(body).hexdigest()
            result["status"] = "ok" if 200 <= result["http_status"] < 400 else "error"
            result["note"] = "Reachability only; vacancy details require manual official-notification review."
    except HTTPError as exc:
        result["http_status"] = exc.code
        result["note"] = "Official portal returned an HTTP error."
    except (URLError, TimeoutError, OSError) as exc:
        result["note"] = type(exc).__name__
    return result

def main():
    source_config = json.loads((ROOT / "sources/sources.json").read_text(encoding="utf-8"))
    sources = source_config["sources"]
    checks = [check_source(s) for s in sources if s.get("enabled")]
    for source in source_config.get("discovery_sources", []):
        if source.get("enabled"):
            checks.append(check_source({**source, "recruitment_url": source["url"], "domain_allowlist": ["tamilanguide.in"]}))
    payload = {"schema_version": "1.0.0", "generated_at": datetime.now(timezone.utc).isoformat(), "checks": checks}
    rendered = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
    for path in (ROOT / "data/source-checks.json", ROOT / "app/data/source-checks.json"):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(rendered, encoding="utf-8")
    ok = sum(c["status"] == "ok" for c in checks)
    print(f"Checked {len(checks)} official portals; {ok} reachable. No vacancies were auto-published.")

if __name__ == "__main__":
    main()
