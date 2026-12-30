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


def classify_url_error(exc):
    reason = str(getattr(exc, "reason", exc) or "")
    low = reason.lower()
    if "certificate has expired" in low:
        return "ssl_cert_expired", "TLS certificate has expired."
    if "hostname mismatch" in low or "doesn't match" in low or "ip address mismatch" in low:
        return "ssl_hostname_mismatch", "TLS certificate hostname mismatch."
    if "unable to get local issuer certificate" in low or "self signed" in low or "self-signed" in low:
        return "ssl_missing_chain", "TLS certificate chain is incomplete or untrusted."
    if "ssl" in low or "certificate" in low or "tls" in low:
        return "ssl_error", "TLS/SSL verification failed."
    if "timed out" in low or "timeout" in low or isinstance(exc, TimeoutError):
        return "timeout", "Connection timed out (portal may be slow or filtering cloud IP ranges)."
    if "name or service not known" in low or "nodename nor servname" in low or "temporary failure in name resolution" in low:
        return "dns_failure", "DNS resolution failed for the configured hostname."
    if "connection reset" in low or "errno 104" in low or "remotedisconnected" in low:
        return "connection_reset", "Remote server reset or closed the connection."
    if "connection refused" in low or "errno 111" in low:
        return "connection_refused", "Remote server refused the connection."
    if "network is unreachable" in low or "errno 101" in low:
        return "network_unreachable", "Network route to the portal is unreachable from this runner."
    return "network_error", type(exc).__name__


def classify_http_error(code):
    if code == 403:
        return "http_403", "Official portal returned HTTP 403 (access denied to automated client)."
    if code == 404:
        return "http_404", "Official portal returned HTTP 404 (URL may have moved)."
    if code in (301, 302, 303, 307, 308):
        return f"http_{code}", f"Official portal returned HTTP {code} redirect without completing."
    return "http_error", f"Official portal returned HTTP {code}."


def check_source(source, opener=urlopen):
    checked_at = datetime.now(timezone.utc).isoformat()
    url = source.get("recruitment_url") or source.get("url") or ""
    domains = source.get("domain_allowlist", [])
    result = {
        "source_id": source.get("id"),
        "name": source.get("name"),
        "region": source.get("region") or "IN",
        "url": url,
        "final_url": None,
        "checked_at": checked_at,
        "status": "error",
        "error_kind": None,
        "http_status": None,
        "content_sha256": None,
        "note": "",
    }
    if not host_allowed(url, domains):
        result["status"] = "blocked"
        result["error_kind"] = "allowlist_blocked"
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
                result["final_url"] = final_url
                result["http_status"] = getattr(response, "status", None) or response.getcode()
                if not host_allowed(final_url, domains):
                    result["status"] = "blocked"
                    result["error_kind"] = "redirect_outside_allowlist"
                    result["note"] = f"Redirected outside configured domain allowlist to {final_url}."
                    return result
                body = response.read(MAX_BYTES)
                result["content_sha256"] = hashlib.sha256(body).hexdigest()
                if 200 <= result["http_status"] < 400:
                    result["status"] = "ok"
                    result["error_kind"] = "ok"
                    result["note"] = "Reachability only; vacancy details require manual official-notification review."
                else:
                    result["status"] = "error"
                    result["error_kind"], result["note"] = classify_http_error(result["http_status"])
                return result
        except HTTPError as exc:
            result["http_status"] = exc.code
            location = exc.headers.get("Location") if exc.headers else None
            if location:
                result["final_url"] = location
            result["error_kind"], result["note"] = classify_http_error(exc.code)
            if exc.code not in {408, 425, 429, 500, 502, 503, 504} or attempt == 1:
                return result
        except (URLError, TimeoutError, OSError) as exc:
            result["error_kind"], result["note"] = classify_url_error(exc)
            if result["error_kind"].startswith("ssl_") or attempt == 1:
                return result
        except Exception as exc:
            # One malformed or unavailable source must never abort the full source report.
            result["error_kind"] = "unexpected_error"
            result["note"] = type(exc).__name__
            return result
        time.sleep(1)
    return result


def build_summary(checks):
    by_error_kind = {}
    for check in checks:
        kind = check.get("error_kind") or check.get("status") or "unknown"
        by_error_kind[kind] = by_error_kind.get(kind, 0) + 1
    return {
        "total": len(checks),
        "ok": sum(check["status"] == "ok" for check in checks),
        "blocked": sum(check["status"] == "blocked" for check in checks),
        "error": sum(check["status"] == "error" for check in checks),
        "by_error_kind": dict(sorted(by_error_kind.items(), key=lambda kv: (-kv[1], kv[0]))),
    }


def main():
    source_config = json.loads((ROOT / "sources/sources.json").read_text(encoding="utf-8"))
    sources = [s for s in source_config["sources"] if s.get("enabled")]
    sources.extend(
        {
            **source,
            "region": source.get("region") or "TN",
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

    summary = build_summary(checks)
    payload = {
        "schema_version": "1.0.0",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "summary": summary,
        "checks": checks,
    }
    rendered = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
    for path in (ROOT / "data/source-checks.json", ROOT / "app/data/source-checks.json"):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(rendered, encoding="utf-8")

    ok = summary["ok"]
    failed = len(checks) - ok
    print(
        f"Checked {len(checks)} configured sources concurrently; "
        f"{ok} reachable, {failed} unavailable/blocked. "
        "Reachability is not vacancy verification; no jobs were auto-published."
    )


if __name__ == "__main__":
    main()
