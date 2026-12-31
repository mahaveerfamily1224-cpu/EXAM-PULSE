"""Automatically publish date-complete, clean records with real application destinations."""
import argparse, json, re
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo
from urllib.parse import urlparse
from validator import validate

ROOT=Path(__file__).resolve().parents[1]
TERMINAL={"rejected","expired","closed"}
FILE_SUFFIXES=(".pdf",".doc",".docx",".xls",".xlsx",".zip",".jpg",".jpeg",".png")
SCRIPT_NOISE=re.compile(r"(?is)\s*(?:function\s+mypopup|function\s+popup|window\.open|document\.write|javascript:).*$")

def clean_public_title(value):
    title=" ".join(str(value or "").split())
    title=SCRIPT_NOISE.sub("",title)
    title=re.split(r"(?i)(?:last date|closing date|application start|opening date|apply online|download|click here)",title)[0]
    title=re.sub(r"\s+"," ",title).strip(" :-|,.;")
    return title[:180].rstrip() if len(title)>7 else ""

def valid_apply_url(job):
    url=str(job.get("application_url") or "")
    p=urlparse(url); path=p.path.lower()
    if p.scheme!="https" or not p.hostname: return False
    if path.endswith(FILE_SUFFIXES) or path.endswith("/loadpdf.php"): return False
    if url.rstrip("/") == str(job.get("official_notification_url") or "").rstrip("/"): return False
    if any(x in path for x in ("/download","/notification","/advertisement","/notice/")): return False
    return True

def normalize(value):
    return re.sub(r"[^a-z0-9]+"," ",str(value or "").lower()).strip()

def deduplicate_jobs(jobs):
    """Deduplicate by exact official notice URL, then notification number/title identity."""
    result=[]; index={}
    for original in jobs:
        job={**original}
        job["post_title"]=clean_public_title(job.get("post_title"))
        notice=str(job.get("official_notification_url") or "").split("#",1)[0].rstrip("/")
        if notice: key=("notice",notice)
        elif job.get("notification_number"): key=("number",normalize(job.get("organization")),normalize(job.get("notification_number")))
        else: key=("title",normalize(job.get("organization")),normalize(job.get("post_title")),str(job.get("application_end") or ""))
        if key not in index:
            index[key]=len(result); result.append(job); continue
        old=result[index[key]]
        old_good=valid_apply_url(old); new_good=valid_apply_url(job)
        if new_good and not old_good: result[index[key]]=job
        elif not old.get("post_title") and job.get("post_title"): old["post_title"]=job["post_title"]
        for field in ("application_url","official_notification_url","application_start","application_end","last_date","vacancies"):
            if not old.get(field) and job.get(field): old[field]=job[field]
    return result

def split_current_jobs(jobs,today=None):
    today=today or datetime.now(ZoneInfo("Asia/Kolkata")).date()
    published,expired_ids,skipped_ids=[],[],[]
    for job in jobs:
        if job.get("status") in TERMINAL: continue
        title=clean_public_title(job.get("post_title"))
        if not title or not valid_apply_url(job):
            skipped_ids.append(job.get("id","<unknown>")); continue
        job["post_title"]=title
        raw_end=job.get("application_end") or job.get("last_date")
        try: end_date=date.fromisoformat(raw_end)
        except (TypeError,ValueError):
            skipped_ids.append(job.get("id","<unknown>")); continue
        if end_date<today:
            job["status"]="expired"; expired_ids.append(job.get("id")); continue
        raw_start=job.get("application_start")
        try: start_date=date.fromisoformat(raw_start) if raw_start else None
        except (TypeError,ValueError): start_date=None
        if start_date and start_date>today:
            job["status"]="upcoming"; skipped_ids.append(job.get("id","<unknown>")); continue
        job["status"]="published"; job["publication_mode"]=job.get("publication_mode") or "automatic"; published.append({**job})
    return published,expired_ids,skipped_ids

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--input",default="data/jobs.json"); ap.add_argument("--out",default="data/published-jobs.json"); args=ap.parse_args()
    input_path=ROOT/args.input; payload=json.loads(input_path.read_text(encoding="utf-8"))
    sources=json.loads((ROOT/"sources/sources.json").read_text(encoding="utf-8"))["sources"]
    by_id={s["id"]:s for s in sources if s.get("enabled") and s.get("source_type")=="official_portal"}
    for s in json.loads((ROOT/"sources/sources.json").read_text(encoding="utf-8")).get("discovery_sources",[]):
        if s.get("enabled"):
            host=(urlparse(s.get("url","")).hostname or "").lower()
            by_id[s["id"]]={**s,"source_type":"discovery_aggregator","domain_allowlist":[host] if host else []}
    deduped=deduplicate_jobs(payload.get("jobs",[]))
    candidates=[j for j in deduped if j.get("status") not in TERMINAL and (j.get("application_end") or j.get("last_date")) and valid_apply_url(j) and clean_public_title(j.get("post_title"))]
    for job in candidates:
        issues=validate(job,by_id,publication=True)
        if issues:
            print(f'Blocked malformed source record {job.get("id","<unknown>")}: '+", ".join(issues))
            raise SystemExit(1)
    published,expired_ids,skipped_ids=split_current_jobs(deduped)
    generated=datetime.now(ZoneInfo("Asia/Kolkata")).isoformat()
    payload["jobs"]=deduped; payload["generated_at"]=generated; payload["last_source_check_at"]=generated
    input_path.write_text(json.dumps(payload,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    out={"schema_version":"1.0.0","generated_at":generated,"jobs":published}
    rendered=json.dumps(out,indent=2,ensure_ascii=False)+"\n"
    dest=ROOT/args.out; dest.parent.mkdir(parents=True,exist_ok=True); dest.write_text(rendered,encoding="utf-8")
    app_dest=ROOT/"app/data/published-jobs.json"; app_dest.parent.mkdir(parents=True,exist_ok=True); app_dest.write_text(rendered,encoding="utf-8")
    # Exam updates are separate from vacancy publication and its application-date rules.
    updates_input=ROOT/"data/exam-updates.json"
    updates_payload=json.loads(updates_input.read_text(encoding="utf-8")) if updates_input.exists() else {"schema_version":"1.0.0","updates":[]}
    approved=[]
    for update in updates_payload.get("updates",[]):
        official=urlparse(str(update.get("official_url") or ""))
        download=urlparse(str(update.get("download_url") or ""))
        if update.get("status") != "published": continue
        if official.scheme != "https" or not official.hostname or not (official.hostname.endswith(".gov.in") or official.hostname.endswith(".nic.in")):
            raise SystemExit(f"Blocked exam update {update.get('id')}: official_url must be an HTTPS government/NIC domain.")
        if download.scheme != "https" or not download.hostname:
            raise SystemExit(f"Blocked exam update {update.get('id')}: download_url must be HTTPS.")
        approved.append(update)
    updates_rendered=json.dumps({"schema_version":"1.0.0","generated_at":generated,"updates":approved},indent=2,ensure_ascii=False)+"\\n"
    (ROOT/"data/exam-updates.json").write_text(updates_rendered,encoding="utf-8")
    app_updates=ROOT/"app/data/exam-updates.json"; app_updates.parent.mkdir(parents=True,exist_ok=True); app_updates.write_text(updates_rendered,encoding="utf-8")
    print(f"Published {len(approved)} exam update(s).")
    print(f"Auto-published {len(published)} clean records; expired {len(expired_ids)}; skipped {len(skipped_ids)} with invalid title/apply link/deadline/start date; removed {len(payload.get('jobs',[]))-len(deduped)} duplicates.")
if __name__=="__main__": main()
