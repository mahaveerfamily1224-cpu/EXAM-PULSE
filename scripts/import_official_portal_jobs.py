"""Import clean official recruitment records with real application destinations."""
import json, re, hashlib
from datetime import date, datetime
from pathlib import Path
from urllib.parse import urlparse, urlunparse

ROOT=Path(__file__).resolve().parents[1]
APPLY=re.compile(r"apply|application|registration|register|online form|submit online",re.I)
NOTICE=re.compile(r"notification|advertisement|notice|download|pdf",re.I)
BAD=re.compile(r"result|admit.?card|call.?letter|answer.?key|short.?list|interview.?schedule|archive|question.?paper|syllabus|tender",re.I)
SCRIPT_NOISE=re.compile(r"(?is)\\s*(?:function\\s+mypopup|function\\s+popup|window\\.open|document\\.write|javascript:).*$")
FILE_SUFFIXES=(".pdf",".doc",".docx",".xls",".xlsx",".zip",".jpg",".jpeg",".png")

def allowed(url,domains):
    p=urlparse(str(url or "")); host=(p.hostname or "").lower().rstrip(".")
    return p.scheme=="https" and any(host==d or host.endswith("."+d) for d in domains)

def is_application_destination(url,label=""):
    """Reject notices/downloads even when their anchor text says Apply."""
    p=urlparse(str(url or "")); path=p.path.lower()
    if p.scheme!="https" or not p.hostname: return False
    if path.endswith(FILE_SUFFIXES) or path.endswith("/loadpdf.php"): return False
    if any(x in path for x in ("/download","/notification","/advertisement","/notice/")): return False
    if re.search(r"\\b(pdf|download|notification|advertisement)\\b",str(label),re.I): return False
    return bool(APPLY.search(str(label)+" "+path) or re.search(r"/(apply|application|registration|register)([-_/]|$)",path,re.I))

def clean_title(lead):
    row=" ".join(str(lead.get("row_text") or "").split())
    anchor=" ".join(str(lead.get("title") or "").split())
    title=row or anchor
    title=SCRIPT_NOISE.sub("",title)
    title=re.split(r"(?i)(?:last date|closing date|application start|opening date|apply online|download|click here)",title)[0].strip(" :-|,.;")
    title=re.sub(r"\\s+"," ",title).strip()
    if len(title)>180: title=title[:180].rsplit(" ",1)[0]
    if not title or BAD.search(title) or len(title)<8: return None
    if not re.search(r"recruit|vacanc|post|position|appointment|engagement|staff|officer|assistant|technician|teacher|nurse|engineer|driver|clerk|trainee|manager",title,re.I):
        return None
    return title

def normalized(value):
    return re.sub(r"[^a-z0-9]+"," ",str(value or "").lower()).strip()

def record_key(job):
    notice=str(job.get("official_notification_url") or "").split("#",1)[0].rstrip("/")
    if notice: return ("notice",notice)
    return ("title",normalized(job.get("organization")),normalized(job.get("post_title")),str(job.get("application_end") or ""))

def deduplicate_records(records):
    """Keep one record per exact official notice, preferring the cleanest title and a usable apply URL."""
    kept={}; order=[]
    for job in records:
        key=record_key(job)
        if key not in kept:
            kept[key]=job; order.append(key); continue
        old=kept[key]
        old_score=(bool(is_application_destination(old.get("application_url"),"")),len(clean_title({"row_text":old.get("post_title")}) or ""))
        new_score=(bool(is_application_destination(job.get("application_url"),"")),len(clean_title({"row_text":job.get("post_title")}) or ""))
        if new_score>old_score: kept[key]={**old,**job}
        else:
            for field in ("application_url","official_notification_url","application_end","application_start","vacancies"):
                if not old.get(field) and job.get(field): old[field]=job[field]
    return [kept[k] for k in order]

def import_leads(jobs,leads,sources,today=None):
    today=today or date.today()
    by_source={s["id"]:s for s in sources if s.get("enabled") and s.get("source_type")=="official_portal"}
    by_id={j.get("id"):j for j in deduplicate_records(jobs)}
    added=updated=skipped=0
    for lead in leads:
        if lead.get("discovery_source")!="official_portal_monitor" or lead.get("status") in {"rejected","expired","closed"}: continue
        source=by_source.get(lead.get("source_id"))
        if not source: skipped+=1; continue
        links=[(str(x.get("label") or ""),x.get("url")) for x in lead.get("detected_link_labels",[]) if allowed(x.get("url"),source.get("domain_allowlist",[]))]
        app=next((u for label,u in links if is_application_destination(u,label)),None)
        note=next((u for label,u in links if NOTICE.search(label+" "+str(u or "")) and (str(u)!=str(app))),None)
        if not app or not note: skipped+=1; continue
        try: end_date=date.fromisoformat(lead.get("observed_application_end"))
        except (TypeError,ValueError): skipped+=1; continue
        if end_date<today: skipped+=1; continue
        title=clean_title(lead)
        if not title: skipped+=1; continue
        start=lead.get("observed_application_start")
        if not start or not re.fullmatch(r"\\d{4}-\\d{2}-\\d{2}",str(start)): start=None
        category=source.get("category") or "central"
        region="TN" if category in {"tamil-nadu","tn-govt","tn"} or str(source.get("id","")).startswith("tn-") else "IN"
        slug=re.sub(r"[^a-z0-9]+","-",title.lower()).strip("-")[:64] or hashlib.sha256(title.encode()).hexdigest()[:12]
        jid=f"official-{source['id']}-{slug}"
        record={"id":jid,"organization":source.get("name",source["id"]),"post_title":title,
          "region":region,"category":category,"source_id":source["id"],"source_type":"official",
          "official_notification_url":note,"application_url":app,"application_start":start,
          "application_end":end_date.isoformat(),"last_date":end_date.isoformat(),"vacancies":None,
          "qualification_summary":"See the official recruitment notification for post-wise educational qualification, age and experience criteria.",
          "qualification_level":"see official notification","location":"Tamil Nadu" if region=="TN" else "All India",
          "selection_process":"As specified in the official notification","status":"detected",
          "last_checked_at":lead.get("last_seen_at") or datetime.now().astimezone().isoformat(),
          "publication_mode":"automatic","summary_en":f"{title}. Check the official notification and application portal for complete details.",
          "data_note":"Discovered from an official recruiting authority page. EXAM PULSE does not authenticate the listing; applicants must verify all details in the official notice."}
        prior=by_id.get(jid)
        if prior and prior.get("status") in {"rejected","expired","closed"}: continue
        by_id[jid]={**(prior or {}),**record}
        if prior: updated+=1
        else: added+=1
    merged=deduplicate_records(list(by_id.values()))
    return merged,{"added":added,"updated":updated,"skipped":skipped,"duplicates_removed":len(by_id)-len(merged)}

def main():
    qpath=ROOT/"data/discovery-queue.json"; jpath=ROOT/"data/jobs.json"
    queue=json.loads(qpath.read_text(encoding="utf-8"))
    payload=json.loads(jpath.read_text(encoding="utf-8"))
    cfg=json.loads((ROOT/"sources/sources.json").read_text(encoding="utf-8"))
    jobs,stats=import_leads(payload.get("jobs",[]),queue.get("leads",[]),cfg.get("sources",[]))
    payload["jobs"]=jobs; payload["generated_at"]=datetime.now().astimezone().isoformat()
    jpath.write_text(json.dumps(payload,indent=2,ensure_ascii=False)+"\\n",encoding="utf-8")
    print("Official portal importer: "+", ".join(f"{k}={v}" for k,v in stats.items())+".")
if __name__=="__main__": main()
