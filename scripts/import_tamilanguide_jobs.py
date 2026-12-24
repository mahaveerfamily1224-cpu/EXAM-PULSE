"""Convert Tamilanguide recruitment articles into app vacancy records automatically."""
import hashlib
import json
import re
from datetime import date, datetime
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
TODAY = date.today()


def first(patterns, text, flags=re.I):
    for pattern in patterns:
        match = re.search(pattern, text, flags)
        if match:
            return match.group(1).strip(" .;:-")
    return None


def iso_date(value):
    if not value:
        return None
    value = value.strip()
    for fmt in ("%d.%m.%Y", "%d/%m/%Y", "%d-%m-%Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(value, fmt).date().isoformat()
        except ValueError:
            pass
    return None


def clean_url(url):
    parsed = urlparse(str(url or ""))
    if parsed.scheme != "https" or not parsed.hostname:
        return None
    host = parsed.hostname.lower().rstrip(".")
    if host in {"tamilanguide.in", "www.tamilanguide.in", "whatsapp.com", "chat.whatsapp.com", "t.me", "telegram.me", "youtube.com", "www.youtube.com", "facebook.com", "www.facebook.com"}:
        return None
    return url


def is_authority_url(url):
    parsed = urlparse(str(url or ""))
    host = (parsed.hostname or "").lower().rstrip(".")
    if not host or not clean_url(url):
        return False
    trusted_suffixes = (".gov.in", ".nic.in", ".gov", ".edu.in", ".ac.in")
    trusted_exact = {
        "ibps.in", "ibpsreg.ibps.in", "tnpscexams.in", "sbi.co.in",
        "opportunities.rbi.org.in", "rbi.org.in", "nats.education.gov.in",
        "apprenticeshipindia.gov.in", "joinindianarmy.nic.in"
    }
    return host in trusted_exact or any(host.endswith(suffix) for suffix in trusted_suffixes)


def article_to_job(lead):
    text = " ".join(str(lead.get("extracted_text") or "").split())
    title = str(lead.get("title") or "").strip()
    if not text or not title:
        return None

    start_raw = first([r"Application Start Date\s*:\s*(\d{1,2}[./-]\d{1,2}[./-]\d{4})",
                       r"Opening Date of online application portal\s*:\s*(\d{1,2}[./-]\d{1,2}[./-]\d{4})"], text)
    end_raw = first([r"Application Last Date\s*:\s*(\d{1,2}[./-]\d{1,2}[./-]\d{4})",
                     r"Closing Date of online application portal\s*:\s*(\d{1,2}[./-]\d{1,2}[./-]\d{4})",
                     r"Last Date(?: to Apply)?\s*:\s*(\d{1,2}[./-]\d{1,2}[./-]\d{4})"], text)
    start, end = iso_date(start_raw), iso_date(end_raw)
    if not end:
        return None

    external = []
    for url in lead.get("detected_external_links", []):
        valid = clean_url(url)
        if valid and valid not in external:
            external.append(valid)
    labels = lead.get("detected_link_labels", [])
    labelled = [(str(x.get("label") or "").lower(), clean_url(x.get("url"))) for x in labels]
    labelled = [(label, url) for label, url in labelled if url]
    notification = next((url for label, url in labelled if any(k in label for k in ("notification", "advertisement", "download", "pdf")) and is_authority_url(url)), None)
    application = next((url for label, url in labelled if any(k in label for k in ("apply", "application form", "online application")) and is_authority_url(url)), None)
    official_site = next((url for label, url in labelled if ("official website" in label or "career page" in label) and is_authority_url(url)), None)
    application = application or official_site
    notification = notification or official_site or application
    # Never send applicants to the discovery article or an arbitrary third-party link.
    # If no official recruiting-authority destination is identifiable, do not import.
    if not notification or not application:
        return None

    org = first([r"Organization Name\s*:\s*(.{3,180}?)(?=\s+(?:Job Category|Employment Type|Notification No|Total No|Place of Posting)\s*:)",
                 r"Organization\s*:\s*(.{3,140}?)(?=\s+(?:Job Category|Total No)\s*:)"], text) or title.split(" Recruitment")[0]
    vacancies = lead.get("vacancies_hint")
    if vacancies is None:
        raw_vacancies = first([r"Total No\.?(?: of)? Vacancies\s*:\s*([\d,]+)",
                               r"(\d[\d,]*)\s+(?:vacancies|posts)"], text)
        try:
            vacancies = int(raw_vacancies.replace(",", "")) if raw_vacancies else None
        except ValueError:
            vacancies = None

    location = first([r"Place of Posting\s*:\s*(.{2,100}?)(?=\s+(?:Application Start Date|Application Last Date|Apply Mode|Official Website)\s*:)"], text)
    category_text = (title + " " + org + " " + text[:1200]).lower()
    if any(x in category_text for x in ("tamil nadu", "tnpsc", "tnrd", "district", "chennai", "chengalpattu", "dhs")):
        category, region = "tn-govt", "IN-TN"
    elif any(x in category_text for x in ("bank", "rbi", "ibps", "nabard", "sebi")):
        category, region = "banking", "IN"
    else:
        category, region = "central", "IN"
    qualification = lead.get("qualification_hint") or first([
        r"Educational Qualification\s*:\s*(.{8,260}?)(?=\s+(?:Age Limit|Age Criteria|Pay Scale|Method of Selection)\s*:)"
    ], text)
    slug = re.sub(r"[^a-z0-9-]+", "-", str(lead.get("id") or title).lower()).strip("-")
    job_id = "tg-" + (slug[:68] or hashlib.sha256(title.encode()).hexdigest()[:16])
    return {
        "id": job_id,
        "organization": org,
        "post_title": title,
        "region": region,
        "category": category,
        "source_id": "recruitment-discovery",
        "source_type": "discovery_aggregator",
        "official_notification_url": notification,
        "application_url": application,
        "application_start": start,
        "application_end": end,
        "last_date": end,
        "vacancies": vacancies,
        "qualification_summary": qualification or "See the linked recruitment notice for qualification details.",
        "qualification_level": "not_specified",
        "location": location or ("Tamil Nadu" if region == "IN-TN" else "All India"),
        "status": "detected",
        "discovery_source": "external_recruitment_discovery",
        "discovery_url": None,
        "last_checked_at": lead.get("last_seen_at") or datetime.now().astimezone().isoformat(),
        "summary_en": f"{title}. Check the original recruitment notification and application link.",
        "data_note": "EXAM PULSE does not authenticate this listing; verify vacancies, eligibility, dates and application details directly with the recruiting authority."
    }


def merge_jobs(existing, leads):
    by_id = {job.get("id"): job for job in existing}
    imported = 0
    skipped = 0
    for lead in leads:
        if lead.get("discovery_source") != "tamilanguide":
            continue
        if lead.get("status") in {"rejected", "expired", "closed"}:
            continue
        job = article_to_job(lead)
        if not job:
            skipped += 1
            continue
        prior = by_id.get(job["id"])
        if prior and prior.get("status") in {"published", "expired", "closed", "rejected"}:
            continue
        if prior and prior.get("status") == "auto_published":
            job["status"] = "auto_published"
        by_id[job["id"]] = {**(prior or {}), **job}
        lead["status"] = "auto_published"
        imported += 1
    return list(by_id.values()), imported, skipped


def main():
    queue_path = ROOT / "data/discovery-queue.json"
    jobs_path = ROOT / "data/jobs.json"
    queue = json.loads(queue_path.read_text(encoding="utf-8"))
    payload = json.loads(jobs_path.read_text(encoding="utf-8"))
    jobs, imported, skipped = merge_jobs(payload.get("jobs", []), queue.get("leads", []))
    payload["jobs"] = jobs
    payload["generated_at"] = datetime.now().astimezone().isoformat()
    jobs_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    queue["generated_at"] = datetime.now().astimezone().isoformat()
    queue_path.write_text(json.dumps(queue, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"External recruitment discovery importer: {imported} date-complete vacancy record(s) added/refreshed; {skipped} lead(s) skipped because a deadline or official authority link was unavailable.")


if __name__ == "__main__":
    main()
