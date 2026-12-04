"""Publish only records that pass the verification gate."""
import argparse,json,sys
from pathlib import Path
from datetime import datetime,timezone
from validator import validate
ROOT=Path(__file__).resolve().parents[1]
def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--input",default="data/jobs.json"); ap.add_argument("--out",default="data/published-jobs.json"); args=ap.parse_args()
    payload=json.loads((ROOT/args.input).read_text(encoding="utf-8"))
    sources=json.loads((ROOT/"sources/sources.json").read_text(encoding="utf-8"))["sources"]
    by_id={s["id"]:s for s in sources if s.get("enabled") and s.get("source_type")=="official_portal" and s.get("verification_mode") in {"manual_review_required","official_notification_review"}}
    published=[]
    for job in payload.get("jobs",[]):
        if job.get("status")!="verified": continue
        issues=validate(job,by_id)
        if issues:
            print(f"Blocked publication for {job.get('id','<unknown>')}: "+", ".join(issues)); sys.exit(1)
        published.append({**job,"status":"published"})
    out={"schema_version":"1.0.0","generated_at":datetime.now(timezone.utc).isoformat(),"jobs":published}
    rendered=json.dumps(out,indent=2,ensure_ascii=False)+"\n"
    dest=ROOT/args.out; dest.parent.mkdir(parents=True,exist_ok=True); dest.write_text(rendered,encoding="utf-8")
    app_dest=ROOT/"app/data/published-jobs.json"; app_dest.parent.mkdir(parents=True,exist_ok=True); app_dest.write_text(rendered,encoding="utf-8")
    print(f"Published {len(published)} verified record(s) to {dest} and {app_dest}.")
if __name__=="__main__": main()
