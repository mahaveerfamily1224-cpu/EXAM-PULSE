"""Automatically publish date-complete recruitment records from enabled official sources."""
import argparse
import json
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo
from urllib.parse import urlparse

from validator import validate

ROOT = Path(__file__).resolve().parents[1]
TERMINAL = {"rejected", "expired", "closed"}


def split_current_jobs(jobs, today=None):
    """Auto-publish records with a valid application window; expire past deadlines."""
    today = today or datetime.now(ZoneInfo("Asia/Kolkata")).date()
    published, expired_ids, skipped_ids = [], [], []
    for job in jobs:
        if job.get("status") in TERMINAL:
            continue
        raw_end = job.get("application_end") or job.get("last_date")
        try:
            end_date = date.fromisoformat(raw_end)
        except (TypeError, ValueError):
            # Never invent an open/closing status when no usable deadline is known.
            skipped_ids.append(job.get("id", "<unknown>"))
            continue
        if end_date < today:
            job["status"] = "expired"
            expired_ids.append(job.get("id"))
            continue
        raw_start = job.get("application_start")
        try:
            start_date = date.fromisoformat(raw_start) if raw_start else None
        except (TypeError, ValueError):
            start_date = None
        if start_date and start_date > today:
            job["status"] = "upcoming"
            skipped_ids.append(job.get("id", "<unknown>"))
            continue
        job["status"] = "auto_published"
        job["publication_mode"] = "automatic"
        published.append({**job})
    return published, expired_ids, skipped_ids


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", default="data/jobs.json")
    ap.add_argument("--out", default="data/published-jobs.json")
    args = ap.parse_args()

    input_path = ROOT / args.input
    payload = json.loads(input_path.read_text(encoding="utf-8"))
    sources = json.loads((ROOT / "sources/sources.json").read_text(encoding="utf-8"))["sources"]
    by_id = {
        s["id"]: s for s in sources
        if s.get("enabled") and s.get("source_type") == "official_portal"
    }
    for s in json.loads((ROOT / "sources/sources.json").read_text(encoding="utf-8")).get("discovery_sources", []):
        if s.get("enabled"):
            host = (urlparse(s.get("url", "")).hostname or "").lower()
            by_id[s["id"]] = {**s, "source_type": "discovery_aggregator", "domain_allowlist": [host] if host else []}

    candidates = [
        job for job in payload.get("jobs", [])
        if job.get("status") not in TERMINAL
        and (job.get("application_end") or job.get("last_date"))
    ]
    for job in candidates:
        issues = validate(job, by_id, publication=True)
        if issues:
            print(f'Blocked malformed source record {job.get("id", "<unknown>")}: ' + ", ".join(issues))
            raise SystemExit(1)

    published, expired_ids, skipped_ids = split_current_jobs(payload.get("jobs", []))
    generated = datetime.now(ZoneInfo("Asia/Kolkata")).isoformat()
    payload["generated_at"] = generated
    payload["last_source_check_at"] = generated
    input_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    out = {"schema_version": "1.0.0", "generated_at": generated, "jobs": published}
    rendered = json.dumps(out, indent=2, ensure_ascii=False) + "\n"
    dest = ROOT / args.out
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(rendered, encoding="utf-8")
    app_dest = ROOT / "app/data/published-jobs.json"
    app_dest.parent.mkdir(parents=True, exist_ok=True)
    app_dest.write_text(rendered, encoding="utf-8")
    print(
        f"Auto-published {len(published)} date-complete source record(s); "
        f"expired {len(expired_ids)}; skipped {len(skipped_ids)} without a usable deadline."
    )


if __name__ == "__main__":
    main()
