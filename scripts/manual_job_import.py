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


def load_updates(path):
    payload = json.loads(path.read_text(encoding="utf-8"))
    records = payload.get("updates", []) if isinstance(payload, dict) else []
    if not isinstance(records, list) or any(not isinstance(item, dict) for item in records):
        raise ValueError("job.json updates must be an array of JSON objects.")
    ids = [str(item.get("id", "")).strip() for item in records]
    if any(not value for value in ids) or len(ids) != len(set(ids)):
        raise ValueError("Every manual update must have a unique, non-empty id.")
    return records


def main():
    incoming = load_records(INCOMING)
    incoming_updates = load_updates(UPDATES_INPUT)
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
    updates_payload = json.loads(UPDATES_CANONICAL.read_text(encoding="utf-8")) if UPDATES_CANONICAL.exists() else {"schema_version": "1.0.0", "updates": []}
    existing_updates = updates_payload.get("updates", [])
    by_update_id = {str(item.get("id")): item for item in existing_updates if item.get("id")}
    update_added = update_updated = 0
    for item in incoming_updates:
        key = str(item["id"]).strip()
        if key in by_update_id:
            by_update_id[key] = {**by_update_id[key], **item}
            update_updated += 1
        else:
            by_update_id[key] = item
            update_added += 1
    updates_payload["updates"] = list(by_update_id.values())
    updates_payload["generated_at"] = datetime.now(ZoneInfo("Asia/Kolkata")).isoformat()
    UPDATES_CANONICAL.parent.mkdir(parents=True, exist_ok=True)
    UPDATES_CANONICAL.write_text(json.dumps(updates_payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Manual import complete: {added} jobs added, {updated} jobs updated; {update_added} exam updates added, {update_updated} updated.")


if __name__ == "__main__":
    main()
