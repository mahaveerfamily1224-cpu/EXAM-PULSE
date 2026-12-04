"""Validate recruitment records and enforce safe publication rules."""
import argparse,json,sys
from pathlib import Path
from urllib.parse import urlparse
ROOT=Path(__file__).resolve().parents[1]
STATUSES={"detected","needs_review","verified","published","rejected","expired"}
REQUIRED=("id","organization","post_title","region","category","source_id","official_notification_url","status")
def valid_https(url):
    p=urlparse(str(url or "")); return p.scheme=="https" and bool(p.netloc)
def host_allowed(url,domains):
    host=(urlparse(str(url or "")).hostname or "").lower().rstrip(".")
    return any(host==d or host.endswith("."+d) for d in domains)
def validate(job,sources_by_id):
    errors=[]
    for field in REQUIRED:
        if not job.get(field): errors.append(f"missing {field}")
    if job.get("status") not in STATUSES: errors.append("invalid status")
    source=sources_by_id.get(job.get("source_id"))
    if job.get("source_id") and source is None: errors.append("unknown source_id")
    if job.get("official_notification_url"):
        if not valid_https(job["official_notification_url"]): errors.append("notification URL must use HTTPS")
        elif source and not host_allowed(job["official_notification_url"],source.get("domain_allowlist",[])): errors.append("notification URL host is not in source allowlist")
    if job.get("application_url") and not valid_https(job["application_url"]): errors.append("application URL must use HTTPS")
    if job.get("status") in {"verified","published"}:
        for field in ("notification_date","last_checked_at","verified_at","reviewed_by"):
            if not job.get(field): errors.append(f"verified/published record requires {field}")
        if job.get("source_type")!="official": errors.append("verified/published record must have source_type=official")
        if job.get("verification_checklist") is not True: errors.append("verified/published record requires verification_checklist=true")
    if job.get("vacancies") is not None and (type(job["vacancies"]) is not int or job["vacancies"]<0): errors.append("vacancies must be a non-negative integer or null")
    return errors
def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--input",default="data/jobs.json"); args=ap.parse_args()
    jobs=json.loads((ROOT/args.input).read_text(encoding="utf-8")).get("jobs",[])
    sources=json.loads((ROOT/"sources/sources.json").read_text(encoding="utf-8"))["sources"]
    by_id={s["id"]:s for s in sources}; failed=0
    for job in jobs:
        issues=validate(job,by_id)
        if issues: failed+=1; print(f'{job.get("id","<no-id>")}: '+", ".join(issues))
    if failed: print(f"Validation failed for {failed} record(s)."); sys.exit(1)
    print(f"Validated {len(jobs)} recruitment record(s).")
if __name__=="__main__": main()
