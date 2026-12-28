"""Build a separate review queue for result and scorecard posts discovered on public pages."""
import json, re
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse
ROOT=Path(__file__).resolve().parents[1]
TERMS=re.compile(r"(?i)result|score\\s*card|selection\\s*list|merit\\s*list|rank\\s*list|provisional\\s*list|final\\s*list")
def build_candidates(leads, existing=None, now=None):
    candidates=dict(existing or {}); added=0
    now=now or datetime.now(timezone.utc).isoformat()
    for lead in leads:
        title=lead.get("title","")
        if lead.get("content_kind")!="result" and not TERMS.search(title): continue
        links=[]
        for item in lead.get("detected_official_links",[]):
            url=item.get("url",""); parsed=urlparse(url); host=(parsed.hostname or "").lower()
            if parsed.scheme=="https" and host and url not in links: links.append(url)
        if not links: continue
        key="discovery-result-"+str(lead.get("id","")); prior=candidates.get(key,{})
        candidates[key]={"id":key,"exam_name_hint":title[:240],"result_type":"result",
          "official_url":links[0],"additional_official_urls":links[1:],
          "discovery_page":lead.get("discovery_url"),
          "first_detected_at":prior.get("first_detected_at",now),"last_seen_at":now,
          "status":prior.get("status","needs_review"),"verification_required":True,
          "review_note":"Confirm the official result publication, exam stage and date before publishing."}
        if not prior: added+=1
    return candidates,added
def main():
    src=ROOT/"data/discovery-queue.json"; dst=ROOT/"data/discovery-result-queue.json"
    queue=json.loads(src.read_text(encoding="utf-8")) if src.exists() else {"leads":[]}
    old=json.loads(dst.read_text(encoding="utf-8")) if dst.exists() else {"candidates":[]}
    prior={x["id"]:x for x in old.get("candidates",[])}; now=datetime.now(timezone.utc).isoformat()
    candidates,added=build_candidates(queue.get("leads",[]),prior,now)
    payload={"schema_version":"1.0.0","generated_at":now,"candidate_count":len(candidates),
      "new_candidates":added,"note":"Discovery only; official confirmation is required before publication.",
      "candidates":sorted(candidates.values(),key=lambda x:(x.get("last_seen_at",""),x["id"]),reverse=True)}
    dst.write_text(json.dumps(payload,indent=2,ensure_ascii=False)+"\\n",encoding="utf-8")
    print(f"Result discovery: {len(candidates)} official-link candidate(s), {added} new; none auto-published.")
if __name__=="__main__": main()