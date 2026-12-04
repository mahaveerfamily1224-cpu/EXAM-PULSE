"""Convert detected link candidates into a human-review queue; do not infer vacancy facts."""
import argparse, json
from pathlib import Path
from datetime import datetime, timezone
ROOT=Path(__file__).resolve().parents[1]
def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--input",default="data/detected.json"); ap.add_argument("--out",default="data/review-queue.json"); args=ap.parse_args()
    src=json.loads((ROOT/args.input).read_text(encoding="utf-8")); queue=[]
    for item in src.get("candidates",[]):
        if item.get("status")!="detected": continue
        queue.append({"candidate_id":f'{item.get("source_id","unknown")}:{item.get("url","")}',"source_id":item.get("source_id"),"title_hint":item.get("title",""),"source_url":item.get("url"),"detected_at":item.get("detected_at"),"status":"needs_review","extracted_fields":{},"review_note":"Human must inspect the official notification and enter facts. Automated detection is not verification."})
    payload={"schema_version":"1.0.0","generated_at":datetime.now(timezone.utc).isoformat(),"items":queue}
    dest=ROOT/args.out; dest.parent.mkdir(parents=True,exist_ok=True); dest.write_text(json.dumps(payload,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(f"Queued {len(queue)} candidate links for manual review.")
if __name__=="__main__": main()
