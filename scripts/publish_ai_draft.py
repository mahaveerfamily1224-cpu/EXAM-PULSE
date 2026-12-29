"""Publish an AI-extracted vacancy only after an explicit repository-owner approval."""
import argparse
import importlib.util
import json
import re
import sys
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))


def _load_manual_publisher():
    spec = importlib.util.spec_from_file_location("manual_publish", ROOT / "scripts/publish_manual_job.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _has_evidence(items, field):
    return any(item.get("field") == field and str(item.get("evidence") or "").strip()
               for item in items if isinstance(item, dict))


def region_code(location):
    value = re.sub(r"[^a-z]+", " ", str(location or "").casefold()).strip()
    if any(term in value for term in ("pan india", "all india", "india wide", "across india")):
        return "IN"
    states = {
        "andhra pradesh":"AP", "arunachal pradesh":"AR", "assam":"AS", "bihar":"BR",
        "chhattisgarh":"CG", "goa":"GA", "gujarat":"GJ", "haryana":"HR",
        "himachal pradesh":"HP", "jharkhand":"JH", "karnataka":"KA", "kerala":"KL",
        "madhya pradesh":"MP", "maharashtra":"MH", "manipur":"MN", "meghalaya":"ML",
        "mizoram":"MZ", "nagaland":"NL", "odisha":"OD", "punjab":"PB",
        "rajasthan":"RJ", "sikkim":"SK", "tamil nadu":"TN", "telangana":"TS",
        "tripura":"TR", "uttar pradesh":"UP", "uttarakhand":"UK", "west bengal":"WB",
        "delhi":"DL", "jammu and kashmir":"JK", "ladakh":"LA",
        "puducherry":"PY", "andaman and nicobar":"AN", "chandigarh":"CH",
        "lakshadweep":"LD", "dadra and nagar haveli":"DN"
    }
    for name, code in states.items():
        if name in value:
            return code
    return ""


def build_ai_job(draft, sources, existing_jobs, actor, issue_number, today=None, now=None):
    today = today or datetime.now(ZoneInfo("Asia/Kolkata")).date()
    now = now or datetime.now(ZoneInfo("Asia/Kolkata"))
    source_data = draft.get("source") or {}
    extracted = draft.get("extracted") or {}
    validation = draft.get("validation") or {}
    evidence = extracted.get("field_evidence") or []

    if draft.get("status") != "awaiting_human_approval" or draft.get("publication_enabled") is not False:
        raise ValueError("Draft is not a review-only AI draft.")
    if source_data.get("verification_status") != "verified_official" or not validation.get("source_domain_verified"):
        raise ValueError("The submitted source is not verified as an official recruiting source.")
    if extracted.get("content_type") != "vacancy":
        raise ValueError("Only a vacancy draft can be approved for the job feed.")

    required = {
        "organization": extracted.get("organization"),
        "post_title": extracted.get("post_title"),
        "notification_number": extracted.get("notification_number"),
        "vacancies": extracted.get("vacancies"),
        "qualification": extracted.get("qualification"),
        "application_end": extracted.get("application_end"),
        "official_notification_url": extracted.get("official_notification_url"),
        "application_url": extracted.get("application_url"),
        "location": extracted.get("location")
    }
    missing = [key for key, value in required.items() if value in (None, "")]
    if missing:
        raise ValueError("Cannot publish: missing required extracted fields: " + ", ".join(missing))

    evidence_requirements = {
        "notification_number": "notification_number",
        "vacancies": "vacancies",
        "qualification": "qualification",
        "application_end": "application_end",
        "application_url": "application_url"
    }
    missing_evidence = [label for label, field in evidence_requirements.items() if not _has_evidence(evidence, field)]
    if missing_evidence:
        raise ValueError("Cannot publish: no exact source evidence for: " + ", ".join(missing_evidence))

    notification_url = str(extracted["official_notification_url"]).strip()
    documents = draft.get("documents") or []
    if not any(doc.get("kind") == "pdf" and doc.get("url") == notification_url for doc in documents):
        raise ValueError("Cannot publish: official notification URL is not a fetched official PDF in this draft.")

    source_id = str(source_data.get("id") or "").strip()
    source = next((item for item in sources if item.get("id") == source_id and item.get("enabled")
                   and item.get("source_type") == "official_portal"), None)
    if not source:
        raise ValueError("Cannot publish: source ID is not an enabled official portal in the registry.")

    region = region_code(extracted.get("location"))
    if not region:
        raise ValueError("Cannot publish: location does not identify a supported state or an All India posting.")

    try:
        end_date = date.fromisoformat(str(extracted["application_end"]))
    except ValueError as exc:
        raise ValueError("Cannot publish: application closing date is not YYYY-MM-DD.") from exc
    if end_date < today:
        raise ValueError("Cannot publish: application deadline has already passed; it belongs in Closed Vacancies.")

    start_date = extracted.get("application_start") or ""
    if start_date:
        try:
            parsed_start = date.fromisoformat(str(start_date))
        except ValueError as exc:
            raise ValueError("Cannot publish: application start date is invalid.") from exc
        if parsed_start > end_date:
            raise ValueError("Cannot publish: application start date is after closing date.")

    inputs = {
        "organization": str(extracted["organization"]),
        "post_title": str(extracted["post_title"]),
        "source_id": source_id,
        "notification_number": str(extracted["notification_number"]),
        "region": region,
        "application_start": str(start_date),
        "application_end": str(extracted["application_end"]),
        "vacancies": str(extracted["vacancies"]),
        "qualification_summary": str(extracted["qualification"]),
        "qualification_level": "See official notification",
        "location": str(extracted["location"]),
        "selection_process": str(extracted.get("selection_process") or "See official notification"),
        "official_notification_url": notification_url,
        "application_url": str(extracted["application_url"]),
        "summary_en": str(extracted.get("summary") or extracted["post_title"]),
        "confirmed_official_notice": "true",
        "confirmed_application_url": "true"
    }
    manual = _load_manual_publisher()
    job = manual.build_manual_job(inputs, sources, existing_jobs, today=today, now=now, actor=actor)
    if extracted.get("age_limit"):
        job["age_note"] = str(extracted["age_limit"])
    job["reviewed_by"] = f"AI evidence reviewed and approved by {actor} in issue #{issue_number}"
    job["data_note"] = f"AI-extracted from the official source and manually approved in GitHub issue #{issue_number}. Check the issue evidence before relying on the listing."
    job["ai_review_issue"] = int(issue_number)
    return job


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--draft", required=True)
    parser.add_argument("--issue-number", required=True, type=int)
    parser.add_argument("--actor", required=True)
    args = parser.parse_args()
    draft = json.loads(Path(args.draft).read_text(encoding="utf-8"))
    jobs_path = ROOT / "data/jobs.json"
    data = json.loads(jobs_path.read_text(encoding="utf-8"))
    sources = json.loads((ROOT / "sources/sources.json").read_text(encoding="utf-8")).get("sources", [])
    job = build_ai_job(draft, sources, data.get("jobs", []), args.actor, args.issue_number)
    data.setdefault("jobs", []).append(job)
    data["generated_at"] = datetime.now(ZoneInfo("Asia/Kolkata")).isoformat()
    jobs_path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Approved AI draft issue #{args.issue_number}; added {job['id']} to the recruitment queue.")


if __name__ == "__main__":
    main()
