"""Patch fetch_url in ai_extract_job.py for resilient retries."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "scripts" / "ai_extract_job.py"

OLD = '''def fetch_url(url, domains):
    if not safe_public_url(url) or not host_matches(urlparse(url).hostname, domains):
        raise ValueError("Fetch URL is outside the selected official source allowlist.")
    opener = build_opener(AllowlistedRedirectHandler(domains))
    req = Request(url, headers={"User-Agent": USER_AGENT, "Accept": "text/html,application/pdf,*/*"})
    with opener.open(req, timeout=25) as response:
        final_url = response.geturl()
        if not safe_public_url(final_url) or not host_matches(urlparse(final_url).hostname, domains):
            raise ValueError("Final URL is outside the selected official source allowlist.")
        raw = response.read(MAX_BYTES + 1)
        if len(raw) > MAX_BYTES:
            raise ValueError("Source document exceeds the 12 MB safety limit.")
        return raw, response.headers.get("Content-Type", ""), final_url
'''

NEW = '''def fetch_url(url, domains, attempts=3):
    """Fetch an allowlisted official URL with short retries for transient network resets."""
    import time
    import urllib.error
    if not safe_public_url(url) or not host_matches(urlparse(url).hostname, domains):
        raise ValueError("Fetch URL is outside the selected official source allowlist.")
    opener = build_opener(AllowlistedRedirectHandler(domains))
    req = Request(url, headers={"User-Agent": USER_AGENT, "Accept": "text/html,application/pdf,*/*"})
    last_error = None
    for attempt in range(1, attempts + 1):
        try:
            with opener.open(req, timeout=25) as response:
                final_url = response.geturl()
                if not safe_public_url(final_url) or not host_matches(urlparse(final_url).hostname, domains):
                    raise ValueError("Final URL is outside the selected official source allowlist.")
                raw = response.read(MAX_BYTES + 1)
                if len(raw) > MAX_BYTES:
                    raise ValueError("Source document exceeds the 12 MB safety limit.")
                return raw, response.headers.get("Content-Type", ""), final_url
        except urllib.error.URLError as exc:
            last_error = exc
            reason = str(getattr(exc, "reason", exc))
            transient = any(token in reason.lower() for token in (
                "connection reset", "timed out", "temporary failure", "network is unreachable",
                "connection refused", "broken pipe", "errno 104", "errno 110"
            ))
            if not transient or attempt >= attempts:
                raise ValueError(
                    f"Could not fetch official URL after {attempt} attempt(s): {reason}. "
                    "Many government portals block or reset cloud/CI IP ranges. "
                    "Retry later, or submit a direct official notification PDF URL that is publicly reachable."
                ) from exc
            time.sleep(2 * attempt)
    raise ValueError(f"Could not fetch official URL: {last_error}")
'''


def main() -> None:
    text = TARGET.read_text(encoding="utf-8")
    if OLD not in text:
        raise SystemExit("fetch_url pattern not found")
    TARGET.write_text(text.replace(OLD, NEW, 1), encoding="utf-8")
    size = TARGET.stat().st_size
    print("patched size", size)
    if size < 30000:
        raise SystemExit("restored file too small")


if __name__ == "__main__":
    main()
