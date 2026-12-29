"""Fetch one official recruitment URL and create an evidence-backed AI draft. Never publishes."""
import argparse, hashlib, ipaddress, json, os, re, socket
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urljoin, urlparse
from urllib.request import HTTPRedirectHandler, Request, build_opener
from bs4 import BeautifulSoup
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
MAX_BYTES = 12 * 1024 * 1024
MAX_TEXT = 24000
USER_AGENT = "EXAM-PULSE-Official-Notice-Reader/1.0"


def host_matches(host, domains):
    host = (host or "").lower().rstrip(".")
    return any(host == d.lower().rstrip(".") or host.endswith("." + d.lower().rstrip(".")) for d in domains)


def safe_public_url(url):
    p = urlparse(str(url or "").strip())
    if p.scheme != "https" or not p.hostname or p.username or p.password:
        return False
    host = p.hostname.lower().rstrip(".")
    if host == "localhost" or host.endswith(".localhost"):
        return False
    try:
        ip = ipaddress.ip_address(host)
        return ip.is_global
    except ValueError:
        try:
            addresses = socket.getaddrinfo(host, p.port or 443, type=socket.SOCK_STREAM)
            return bool(addresses) and all(ipaddress.ip_address(x[4][0]).is_global for x in addresses)
        except (socket.gaierror, ValueError):
            return False


def identify_source(url, sources, source_id="", pending_sources=None):
    source_id = (source_id or "").strip().lower()
    p = urlparse(url)
    if not safe_public_url(url):
        raise ValueError("Only public HTTPS URLs are accepted.")
    pending_sources = pending_sources or []
    if source_id:
        chosen = next((s for s in sources if s.get("id") == source_id and s.get("enabled")
                       and s.get("source_type") == "official_portal"), None)
        if chosen:
            if not host_matches(p.hostname, chosen.get("domain_allowlist", [])):
                raise ValueError("The URL host does not match the selected enabled official source.")
            return chosen, True
        candidate = next((s for s in pending_sources if s.get("id") == source_id), None)
        if candidate and host_matches(p.hostname, candidate.get("domain_allowlist", [])):
            return candidate, False
        raise ValueError("Unknown source_id or URL host mismatch.")
    matches = [s for s in sources if s.get("enabled") and s.get("source_type") == "official_portal"
               and host_matches(p.hostname, s.get("domain_allowlist", []))]
    if len(matches) > 1:
        ids = ", ".join(s.get("id", "") for s in matches)
        raise ValueError("This official domain maps to multiple source entries. Supply source_id to disambiguate: " + ids)
    if matches:
        return matches[0], True
    pending_matches = [s for s in pending_sources if host_matches(p.hostname, s.get("domain_allowlist", []))]
    if pending_matches:
        return pending_matches[0], False
    host = (p.hostname or "").lower().rstrip(".")
    slug = re.sub(r"[^a-z0-9]+", "-", host).strip("-")[:48] or "unknown"
    candidate = {
        "id": "pending-" + slug, "name": host, "category": "unverified",
        "source_type": "unverified_candidate", "enabled": False,
        "domain_allowlist": [host], "verification_status": "pending",
        "first_seen": datetime.now(timezone.utc).date().isoformat(),
        "last_seen": datetime.now(timezone.utc).date().isoformat(),
        "submitted_urls": [url], "submission_count": 1
    }
    return candidate, False


def update_pending_registry(candidate, pending_registry, submitted_url):
    entries = pending_registry.setdefault("sources", [])
    existing = next((item for item in entries if item.get("id") == candidate["id"]), None)
    today = datetime.now(timezone.utc).date().isoformat()
    if existing:
        if submitted_url not in existing.setdefault("submitted_urls", []):
            existing["submitted_urls"].append(submitted_url)
            existing["submission_count"] = int(existing.get("submission_count", 0)) + 1
        existing["last_seen"] = today
    else:
        entries.append(candidate)
    pending_registry["schema_version"] = "1.0.0"
    pending_registry["sources"] = sorted(entries, key=lambda item: item.get("id", ""))


class AllowlistedRedirectHandler(HTTPRedirectHandler):
    def __init__(self, domains):
        super().__init__()
        self.domains = domains

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        absolute = urljoin(req.full_url, newurl)
        if not safe_public_url(absolute) or not host_matches(urlparse(absolute).hostname, self.domains):
            raise ValueError("Redirect left the selected official source domain; fetch stopped.")
        return super().redirect_request(req, fp, code, msg, headers, absolute)


def fetch_url(url, domains, attempts=3):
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
            # Some official portals (including CRPF) reset connections from cloud runners.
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
