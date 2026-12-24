"""Validate recruitment records without a human-review publication gate."""
import argparse
import json
import sys
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
STATUSES = {"detected", "needs_review", "verified", "published", "auto_published", "rejected", "expired", "closed"}
REQUIRED = ("id", "organization", "post_title", "region", "category", "source_id", "official_notification_url", "status")


def valid_https(url):
    parsed = urlparse(str(url or ""))
    return parsed.scheme == "https" and bool(parsed.netloc)


def host_allowed(url, domains):
    host = (urlparse(str(url or "")).hostname or "").lower().rstrip(".")
    return any(host == domain or host.endswith("." + domain) for domain in domains)


def validate(job, sources_by_id, publication=False):
    errors = []
    for field in REQUIRED:
        if not job.get(field):
            errors.append(f"missing {field}")
    if job.get("status") not in STATUSES:
        errors.append("invalid status")
    source = sources_by_id.get(job.get("source_id"))
    if job.get("source_id") and source is None:
        errors.append("unknown or disabled source_id")
    if publication and source and source.get("source_type") not in {"official_portal", "discovery_aggregator"}:
        errors.append("source is not an enabled official portal")
    if job.get("official_notification_url"):
        if not valid_https(job["official_notification_url"]):
            errors.append("notification URL must use HTTPS")
        elif source and source.get("source_type") != "discovery_aggregator" and not host_allowed(job["official_notification_url"], source.get("domain_allowlist", [])):
            errors.append("notification URL host is not in source allowlist")
    if job.get("application_url") and not valid_https(job["application_url"]):
        errors.append("application URL must use HTTPS")
    if publication:
        if not (job.get("application_end") or job.get("last_date")):
            errors.append("automatic publication requires a closing date")
        if not (job.get("official_notification_url") or job.get("application_url")):
            errors.append("automatic publication requires an official source link")
    if job.get("vacancies") is not None and (type(job["vacancies"]) is not int or job["vacancies"] < 0):
        errors.append("vacancies must be a non-negative integer or null")
    return errors


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", default="data/jobs.json")
    args = ap.parse_args()
    jobs = json.loads((ROOT / args.input).read_text(encoding="utf-8")).get("jobs", [])
    sources = json.loads((ROOT / "sources/sources.json").read_text(encoding="utf-8"))["sources"]
    by_id = {source["id"]: source for source in sources if source.get("enabled")}
    for source in json.loads((ROOT / "sources/sources.json").read_text(encoding="utf-8")).get("discovery_sources", []):
        if source.get("enabled"):
            host = (urlparse(source.get("url", "")).hostname or "").lower()
            by_id[source["id"]] = {**source, "source_type": "discovery_aggregator", "domain_allowlist": [host] if host else []}
    failed = 0
    for job in jobs:
        issues = validate(job, by_id)
        if issues:
            failed += 1
            print(f'{job.get("id", "<no-id>")}: ' + ", ".join(issues))
    if failed:
        print(f"Validation failed for {failed} record(s).")
        sys.exit(1)
    print(f"Validated {len(jobs)} recruitment record(s).")


if __name__ == "__main__":
    main()
