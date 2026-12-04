"""Publish only records that pass the verification gate."""
import argparse,json,sys
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1]
def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--input",default="data/jobs.json"); ap.add_argument("--out",default="data/published-jobs.json"); args=ap.parse_args()
    payload=json.loads((ROOT/args.input).read_text(encoding="utf-8"))
    sources=json.loads((ROOT/"sources/sources.json").read_text(encoding="utf-8"))["sources"]
    allowed={s["id"] for s in sources if s.get("enabled") and s.get("verification_mode")=="manual_review_required"}
    published=[]
    for job in payload.get("jobs",[]):
        if job.get("status")!="verified": continue
        required=("id","organization","post_title","source_id","official_notification_url","notification_date","last_checked_at","verified_at","reviewed_by")
        if any(not job.get(k) for k in required) or job.get("source_id") not in allowed or job.get("source_type")!="official" or job.get("verification_checklist") is not True:
            print(f"Blocked publication for {job.get('id','<unknown>')}: verification gate incomplete.")
            sys.exit(1)
        published.append({**job,"status":"published"})
    out={"schema_version":"1.0.0","generated_at":datetime.now(timezone.utc).isoformat(),"jobs":published}
    dest=ROOT/args.out; dest.parent.mkdir(parents=True,exist_ok=True); dest.write_text(json.dumps(out,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(f"Published {len(published)} verified record(s).")
if __name__=="__main__": main()
