"""Check official recruitment portals concurrently for reachability only; never infer or publish vacancies."""
import hashlib
import time
import json
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
MAX_BYTES = 1_000_000
REQUEST_TIMEOUT_SECONDS = 15
MAX_WORKERS = 12


def host_allowed(url, domains):
    host = (urlparse(url).hostname or "").lower().rstrip(".")
    return bool(host) and any(host == d or host.endswith("." + d) for d in domains)


def check_source(source, opener=urlopen):
    checked_at = datetime.now(timezone.utc).isoformat()
    url = source.get("recruitment_url") or source.get("url") or ""
    domains = source.get("domain_allowlist", [])
    result = {
        "source_id": source.get("id"),
        "name": source.get("name"),
        "url": url,
        "checked_at": checked_at,
        "status": "error",
        "http_status": None,
        "content_sha256": None,
        "note": "",
    }
    if not host_allowed(url, domains):
        result["status"] = "blocked"
        result["note"] = "Configured URL is outside the official domain allowlist."
        return result
    request = Request(
        url,
        headers={"User-Agent": "EXAM-PULSE-SourceMonitor/1.0 (official portal reachability check)"},
    )
    for attempt in range(2):
        try:
            with opener(request, timeout=REQUEST_TIMEOUT_SECONDS) as response:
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
                return result
        except HTTPError as exc:
            result["http_status"] = exc.code
            result["note"] = "Official portal returned an HTTP error."
            if exc.code not in {408, 425, 429, 500, 502, 503, 504} or attempt == 1:
                return result
        except (URLError, TimeoutError, OSError) as exc:
            result["note"] = type(exc).__name__
            if attempt == 1:
                return result
        except Exception as exc:
            # One malformed or unavailable source must never abort the full source report.
            result["note"] = type(exc).__name__
            return result
        time.sleep(1)
    return result


def main():
    source_config = json.loads((ROOT / "sources/sources.json").read_text(encoding="utf-8"))
    sources = [s for s in source_config["sources"] if s.get("enabled")]
    sources.extend(
        {
            **source,
            "recruitment_url": source["url"],
            "domain_allowlist": ["tamilanguide.in"],
        }
        for source in source_config.get("discovery_sources", [])
        if source.get("enabled")
    )

    # Bounded concurrency prevents a slow government portal from serially delaying
    # the other checks. executor.map preserves source order in the report.
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as pool:
        checks = list(pool.map(check_source, sources))

    payload = {
        "schema_version": "1.0.0",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "checks": checks,
    }
    rendered = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
    for path in (ROOT / "data/source-checks.json", ROOT / "app/data/source-checks.json"):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(rendered, encoding="utf-8")

    ok = sum(check["status"] == "ok" for check in checks)
    failed = len(checks) - ok
    print(
        f"Checked {len(checks)} configured sources concurrently; "
        f"{ok} reachable, {failed} unavailable/blocked. "
        "Reachability is not vacancy verification; no jobs were auto-published."
    )


if __name__ == "__main__":
    main()
