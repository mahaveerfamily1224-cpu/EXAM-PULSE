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


def clean_public_text(value):
    return SCRIPT_NOISE.sub("", " ".join(str(value or "").split())).strip()

def deduplicate_jobs(jobs):
    """Deduplicate by exact official notice URL, then notification number/title identity."""
    result=[]; index={}
    for original in jobs:
        job={**original}
        job["post_title"]=clean_public_title(job.get("post_title"))
        for field in ("summary_en","summary_ta","data_note"):
            if job.get(field):
                job[field]=clean_public_text(job[field])
        raw_id=str(job.get("id") or "")
        cleaned_id=re.sub(r"(?i)-(?:function(?:-my\w*|-po\w*)?|window-open|document-write).*$","",raw_id).rstrip("-")
        if cleaned_id and cleaned_id!=raw_id:
            job["id"]=cleaned_id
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
            if job.get("status") in {"published","auto_published"}:
                job["status"]="needs_review"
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
            job["status"]="upcoming"
            job["publication_mode"]=job.get("publication_mode") or "automatic"
            published.append({**job})
            continue
        job["status"]="published"; job["publication_mode"]=job.get("publication_mode") or "automatic"; published.append({**job})
    return published,expired_ids,skipped_ids


def split_closed_jobs(jobs,today=None,limit=200):
    """Return a bounded archive of expired/closed jobs with a usable official notice URL."""
    today=today or datetime.now(ZoneInfo("Asia/Kolkata")).date()
    archived=[]
    for job in jobs:
        status=str(job.get("status") or "").lower()
        if status=="rejected":
            continue
        raw_end=job.get("application_end") or job.get("last_date")
        try:
            end_date=date.fromisoformat(raw_end)
        except (TypeError,ValueError):
            end_date=None
        is_closed=status in {"expired","closed"} or (end_date is not None and end_date<today)
        if not is_closed:
            continue
        title=clean_public_title(job.get("post_title"))
        notice=urlparse(str(job.get("official_notification_url") or ""))
        if not title or notice.scheme!="https" or not notice.hostname:
            continue
        item={**job,"post_title":title}
        item["status"]="closed" if status=="closed" else "expired"
        archived.append(item)
    archived.sort(key=lambda item: str(item.get("application_end") or item.get("last_date") or ""),reverse=True)
    return archived[:max(0,int(limit))]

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
    closed=split_closed_jobs(deduped)
    generated=datetime.now(ZoneInfo("Asia/Kolkata")).isoformat()
    payload["jobs"]=deduped; payload["generated_at"]=generated; payload["last_source_check_at"]=generated
    input_path.write_text(json.dumps(payload,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    out={"schema_version":"1.0.0","generated_at":generated,"jobs":published}
    rendered=json.dumps(out,indent=2,ensure_ascii=False)+"\n"
    dest=ROOT/args.out; dest.parent.mkdir(parents=True,exist_ok=True); dest.write_text(rendered,encoding="utf-8")
    app_dest=ROOT/"app/data/published-jobs.json"; app_dest.parent.mkdir(parents=True,exist_ok=True); app_dest.write_text(rendered,encoding="utf-8")
    closed_payload={"schema_version":"1.0.0","generated_at":generated,"jobs":closed}
    closed_rendered=json.dumps(closed_payload,indent=2,ensure_ascii=False)+"\n"
    closed_dest=ROOT/"data/closed-jobs.json"; closed_dest.write_text(closed_rendered,encoding="utf-8")
    closed_app_dest=ROOT/"app/data/closed-jobs.json"; closed_app_dest.write_text(closed_rendered,encoding="utf-8")
    print(f"Auto-published {len(published)} active/upcoming records; archived {len(closed)} closed records; expired {len(expired_ids)}; skipped {len(skipped_ids)} with invalid title/apply link/deadline/start date; removed {len(payload.get('jobs',[]))-len(deduped)} duplicates.")
if __name__=="__main__": main()
