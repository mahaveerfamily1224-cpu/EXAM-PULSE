"""Import only official-portal rows with an explicit deadline and official apply link."""
import json, re, hashlib
from datetime import date, datetime
from pathlib import Path
from urllib.parse import urlparse

ROOT=Path(__file__).resolve().parents[1]
APPLY=re.compile(r"apply|application|registration|register|online form|submit online",re.I)
NOTICE=re.compile(r"notification|advertisement|notice|download|pdf",re.I)
BAD=re.compile(r"result|admit.?card|call.?letter|answer.?key|short.?list|interview.?schedule|archive|question.?paper|syllabus|tender",re.I)

def allowed(url,domains):
    p=urlparse(str(url or "")); host=(p.hostname or "").lower().rstrip(".")
    return p.scheme=="https" and any(host==d or host.endswith("."+d) for d in domains)

def clean_title(lead):
    row=" ".join(str(lead.get("row_text") or "").split())
    anchor=" ".join(str(lead.get("title") or "").split())
    title=row or anchor
    title=re.split(r"(?i)(?:last date|closing date|application start|opening date|apply online|download)",title)[0].strip(" :-|,")
    if len(title)>180: title=title[:180].rsplit(" ",1)[0]
    if not title or BAD.search(title) or len(title)<8: return None
    if not re.search(r"recruit|vacanc|post|position|appointment|engagement|staff|officer|assistant|technician|teacher|nurse|engineer|driver|clerk",title,re.I):
        return None
    return title

def import_leads(jobs,leads,sources,today=None):
    today=today or date.today()
    by_source={s["id"]:s for s in sources if s.get("enabled") and s.get("source_type")=="official_portal"}
    by_id={j.get("id"):j for j in jobs}
    added=updated=skipped=0
    for lead in leads:
        if lead.get("discovery_source")!="official_portal_monitor" or lead.get("status") in {"rejected","expired","closed"}: continue
        source=by_source.get(lead.get("source_id"))
        if not source: skipped+=1; continue
        labels=lead.get("detected_link_labels",[])
        links=[(str(x.get("label") or ""),x.get("url")) for x in labels if allowed(x.get("url"),source.get("domain_allowlist",[]))]
        app=next((u for label,u in links if APPLY.search(label+" "+str(u or ""))),None)
        note=next((u for label,u in links if NOTICE.search(label+" "+str(u or ""))),None)
        if not app or not note: skipped+=1; continue
        end=lead.get("observed_application_end")
        start=lead.get("observed_application_start")
        try: end_date=date.fromisoformat(end)
        except (TypeError,ValueError): skipped+=1; continue
        if end_date<today: skipped+=1; continue
        title=clean_title(lead)
        if not title: skipped+=1; continue
        if not start: start=None
        elif not re.fullmatch(r"\d{4}-\d{2}-\d{2}",str(start)): start=None
        category=source.get("category") or "central"
        region="TN" if category in {"tamil-nadu","tn-govt","tn"} or str(source.get("id","")).startswith("tn-") else "IN"
        slug=re.sub(r"[^a-z0-9]+","-",title.lower()).strip("-")[:64] or hashlib.sha256(title.encode()).hexdigest()[:12]
        jid=f"official-{source['id']}-{slug}"
        record={"id":jid,"organization":source.get("name",source["id"]),"post_title":title,
          "region":region,"category":category,"source_id":source["id"],"source_type":"official",
          "official_notification_url":note,"application_url":app,"application_start":start,
          "application_end":end,"last_date":end,"vacancies":None,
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
    return list(by_id.values()),{"added":added,"updated":updated,"skipped":skipped}

def main():
    qpath=ROOT/"data/discovery-queue.json"; jpath=ROOT/"data/jobs.json"
    queue=json.loads(qpath.read_text(encoding="utf-8"))
    payload=json.loads(jpath.read_text(encoding="utf-8"))
    cfg=json.loads((ROOT/"sources/sources.json").read_text(encoding="utf-8"))
    jobs,stats=import_leads(payload.get("jobs",[]),queue.get("leads",[]),cfg.get("sources",[]))
    payload["jobs"]=jobs; payload["generated_at"]=datetime.now().astimezone().isoformat()
    jpath.write_text(json.dumps(payload,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(f"Official portal row importer: {stats['added']} added, {stats['updated']} refreshed, {stats['skipped']} skipped (missing explicit deadline/title/apply link).")

if __name__=="__main__": main()
