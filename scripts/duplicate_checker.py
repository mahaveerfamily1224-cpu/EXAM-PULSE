"""Flag likely duplicate recruitment records without deleting or merging them."""
import argparse,json,re,unicodedata
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def norm(value):
    value=unicodedata.normalize("NFKD",str(value or "")).casefold()
    return re.sub(r"[^a-z0-9]+"," ",value).strip()
def key(job):
    notice=norm(job.get("notification_number"))
    if notice: return (norm(job.get("organization")),notice)
    return (norm(job.get("organization")),norm(job.get("post_title")),norm(job.get("recruitment_year")))
def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--input",default="data/jobs.json"); ap.add_argument("--out",default="data/duplicate-report.json"); args=ap.parse_args()
    jobs=json.loads((ROOT/args.input).read_text(encoding="utf-8")).get("jobs",[])
    seen={}; duplicates=[]
    for job in jobs:
        k=key(job)
        if not any(k): continue
        if k in seen: duplicates.append({"first_id":seen[k],"duplicate_id":job.get("id"),"match_key":list(k),"action":"manual_review"})
        else: seen[k]=job.get("id")
    report={"schema_version":"1.0.0","duplicate_groups":duplicates}
    dest=ROOT/args.out; dest.parent.mkdir(parents=True,exist_ok=True); dest.write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(f"Found {len(duplicates)} possible duplicates. No records were deleted.")
if __name__=="__main__": main()
