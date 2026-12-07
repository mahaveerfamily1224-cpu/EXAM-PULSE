"""Publish verified jobs only while their application window is open."""
import argparse
import json
import sys
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from validator import validate

ROOT = Path(__file__).resolve().parents[1]


def split_current_jobs(jobs, today=None):
    """Mark past-deadline verified jobs expired and return currently actionable jobs."""
    today = today or datetime.now(ZoneInfo("Asia/Kolkata")).date()
    published = []
    expired_ids = []
    for job in jobs:
        if job.get("status") != "verified":
            continue
        raw_end = job.get("application_end")
        try:
            end_date = date.fromisoformat(raw_end)
        except (TypeError, ValueError):
            raise ValueError(
                f"{job.get('id', '<unknown>')}: verified job needs a valid ISO application_end"
            )
        if end_date < today:
            job["status"] = "expired"
            expired_ids.append(job.get("id"))
            continue
        published.append({**job, "status": "published"})
    return published, expired_ids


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
        if s.get("enabled")
        and s.get("source_type") == "official_portal"
        and s.get("verification_mode") in {"manual_review_required", "official_notification_review"}
    }

    for job in payload.get("jobs", []):
        if job.get("status") != "verified":
            continue
        issues = validate(job, by_id)
        if issues:
            print(f'Blocked publication for {job.get("id", "<unknown>")}: ' + ", ".join(issues))
            sys.exit(1)

    published, expired_ids = split_current_jobs(payload.get("jobs", []))
    payload["generated_at"] = datetime.now(ZoneInfo("Asia/Kolkata")).isoformat()
    payload["last_source_check_at"] = payload["generated_at"]
    input_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    out = {
        "schema_version": "1.0.0",
        "generated_at": datetime.now(ZoneInfo("Asia/Kolkata")).isoformat(),
        "jobs": published,
    }
    rendered = json.dumps(out, indent=2, ensure_ascii=False) + "\n"
    dest = ROOT / args.out
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(rendered, encoding="utf-8")
    app_dest = ROOT / "app/data/published-jobs.json"
    app_dest.parent.mkdir(parents=True, exist_ok=True)
    app_dest.write_text(rendered, encoding="utf-8")
    print(
        f"Published {len(published)} active verified record(s); "
        f"marked {len(expired_ids)} past-deadline record(s) expired."
    )


if __name__ == "__main__":
    main()
