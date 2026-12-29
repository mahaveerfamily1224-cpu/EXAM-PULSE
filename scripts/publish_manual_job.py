"""Add one administrator-verified vacancy from workflow_dispatch inputs."""
import json
import os
import re
import sys
from datetime import date, datetime
from pathlib import Path
from urllib.parse import urlparse
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from validator import host_allowed, valid_https
from publisher import valid_apply_url

def build_manual_job(inputs, sources, existing_jobs, today=None, now=None, actor=""):
    today = today or datetime.now(ZoneInfo("Asia/Kolkata")).date()
    now = now or datetime.now(ZoneInfo("Asia/Kolkata"))
    required = ("organization", "post_title", "source_id", "official_notification_url", "application_url", "application_end", "qualification_summary", "region")
    missing = [key for key in required if not str(inputs.get(key, "")).strip()]
    if missing:
        raise ValueError("Missing required fields: " + ", ".join(missing))
    if str(inputs.get("confirmed_official_notice", "")).lower() != "true":
        raise ValueError("Confirm that the notification was checked on the official source.")
    if str(inputs.get("confirmed_application_url", "")).lower() != "true":
        raise ValueError("Confirm that the Apply link opens the official application portal.")

    source = next((s for s in sources if s.get("id") == inputs["source_id"] and s.get("enabled") and s.get("source_type") == "official_portal"), None)
    if not source:
        raise ValueError("Choose an enabled official source ID from the source registry.")
    notice_url = inputs["official_notification_url"].strip()
    apply_url = inputs["application_url"].strip()
    if not valid_https(notice_url) or not host_allowed(notice_url, source.get("domain_allowlist", [])):
        raise ValueError("Notification URL must be HTTPS and belong to the selected official source domain.")
    if not valid_https(apply_url):
        raise ValueError("Application URL must be a valid HTTPS link.")
    if not valid_apply_url({"application_url": apply_url, "official_notification_url": notice_url}):
        raise ValueError("Apply URL looks like a document/download link, not an application destination.")

    try:
        end_date = date.fromisoformat(inputs["application_end"].strip())
    except ValueError:
        raise ValueError("Application end date must use YYYY-MM-DD.")
    if end_date < today:
        raise ValueError("This vacancy's application deadline has already passed.")
    start_raw = inputs.get("application_start", "").strip()
    if start_raw:
        try:
            start_date = date.fromisoformat(start_raw)
        except ValueError:
            raise ValueError("Application start date must use YYYY-MM-DD.")
        if start_date > end_date:
            raise ValueError("Application start date cannot be after the closing date.")
    else:
        start_date = None

    vacancies_raw = str(inputs.get("vacancies", "")).strip()
    if vacancies_raw:
        if not vacancies_raw.isdigit() or int(vacancies_raw) <= 0:
            raise ValueError("Vacancies must be a positive whole number, or leave it blank if not stated.")
        vacancies = int(vacancies_raw)
    else:
        vacancies = None

    notification_number = inputs.get("notification_number", "").strip()
    for old in existing_jobs:
        old_notice = str(old.get("official_notification_url") or "").split("#", 1)[0].rstrip("/")
        if old_notice and old_notice == notice_url.split("#", 1)[0].rstrip("/"):
            raise ValueError("This official notification URL already exists in EXAM PULSE.")
        if notification_number and old.get("source_id") == inputs["source_id"] and str(old.get("notification_number") or "").strip().lower() == notification_number.lower():
            raise ValueError("This notification number already exists for the selected source.")

    slug = re.sub(r"[^a-z0-9]+", "-", inputs["post_title"].lower()).strip("-")[:64]
    job_id = f"manual-{inputs['source_id']}-{slug}"
    existing_ids = {j.get("id") for j in existing_jobs}
    if job_id in existing_ids:
        job_id = f"{job_id}-{now.strftime('%Y%m%d%H%M%S')}"

    job = {
        "id": job_id,
        "organization": inputs["organization"].strip(),
        "post_title": inputs["post_title"].strip(),
        "region": inputs["region"].strip().upper(),
        "category": source.get("category", "central"),
        "source_id": source["id"],
        "source_type": "official",
        "notification_number": notification_number or None,
        "official_notification_url": notice_url,
        "application_url": apply_url,
        "application_start": start_raw or None,
        "application_end": end_date.isoformat(),
        "vacancies": vacancies,
        "qualification_summary": inputs["qualification_summary"].strip(),
        "qualification_level": inputs.get("qualification_level", "").strip() or "See official notification",
        "location": inputs.get("location", "").strip() or ("Tamil Nadu" if inputs["region"].strip().upper() == "TN" else "All India"),
        "selection_process": inputs.get("selection_process", "").strip() or "As specified in the official notification",
        "status": "detected",
        "last_checked_at": now.isoformat(),
        "verified_at": now.isoformat(),
        "reviewed_by": f"Manual official-source check by {actor or 'repository administrator'}",
        "verification_checklist": True,
        "summary_en": inputs.get("summary_en", "").strip() or inputs["post_title"].strip(),
        "data_note": "Manually entered after checking the official notification and application portal.",
        "publication_mode": "manual"
    }
    return {k: v for k, v in job.items() if v is not None}

def main():
    data_path = ROOT / "data/jobs.json"
    data = json.loads(data_path.read_text(encoding="utf-8"))
    registry = json.loads((ROOT / "sources/sources.json").read_text(encoding="utf-8"))
    inputs = {k: os.environ.get("INPUT_" + k.upper(), "") for k in (
        "organization", "post_title", "source_id", "notification_number", "region",
        "application_start", "application_end", "vacancies", "qualification_summary",
        "qualification_level", "location", "selection_process", "official_notification_url",
        "application_url", "summary_en", "confirmed_official_notice", "confirmed_application_url"
    )}
    job = build_manual_job(inputs, registry.get("sources", []), data.get("jobs", []), actor=os.environ.get("GITHUB_ACTOR", ""))
    data.setdefault("jobs", []).append(job)
    data["generated_at"] = datetime.now(ZoneInfo("Asia/Kolkata")).isoformat()
    data_path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Added {job['id']} to the recruitment queue. The publishing workflow will now validate and update the app feed.")

if __name__ == "__main__":
    main()
