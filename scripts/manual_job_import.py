"""Merge manually maintained job.json records into the canonical recruitment dataset."""
import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
INCOMING = ROOT / "job.json"
CANONICAL = ROOT / "data/jobs.json"
UPDATES_INPUT = ROOT / "job.json"
UPDATES_CANONICAL = ROOT / "data/exam-updates.json"


def load_records(path):
    payload = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(payload, list):
        records = payload
    elif isinstance(payload, dict) and isinstance(payload.get("jobs"), list):
        records = payload["jobs"]
    elif isinstance(payload, dict) and payload.get("id"):
        records = [payload]
    else:
        raise ValueError("job.json must contain one job object, a list of job objects, or an object with a jobs array.")
    if any(not isinstance(item, dict) for item in records):
        raise ValueError("Every entry in job.json must be a JSON object.")
    ids = [str(item.get("id", "")).strip() for item in records]
    if any(not value for value in ids):
        raise ValueError("Every manual job must have a non-empty id.")
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate job IDs found inside job.json.")
    return records


def main():
    incoming = load_records(INCOMING)
    payload = json.loads(CANONICAL.read_text(encoding="utf-8"))
    existing = payload.get("jobs", [])
    if not isinstance(existing, list):
        raise ValueError("data/jobs.json must contain a jobs array.")
    by_id = {str(job.get("id")): job for job in existing if job.get("id")}
    added = updated = 0
    for job in incoming:
        key = str(job["id"]).strip()
        if key in by_id:
            by_id[key] = {**by_id[key], **job}
            updated += 1
        else:
            by_id[key] = job
            added += 1
    payload["jobs"] = list(by_id.values())
    payload["generated_at"] = datetime.now(ZoneInfo("Asia/Kolkata")).isoformat()
    CANONICAL.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Manual job import complete: {added} added, {updated} updated, {len(incoming)} input record(s).")


if __name__ == "__main__":
    main()
