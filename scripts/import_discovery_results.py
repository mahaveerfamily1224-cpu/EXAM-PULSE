"""Build a separate review queue for result and scorecard posts discovered on public pages."""
import json, re
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse
ROOT=Path(__file__).resolve().parents[1]
TERMS=re.compile(r"(?i)result|score\s*card|selection\s*list|merit\s*list|rank\s*list|provisional\s*list|final\s*list|answer\s*key|response\s*sheet|admit\s*card|hall\s*ticket|call\s*letter|cut[\s-]*off|document\s*verification")
RULES=[
 ("admit_card",re.compile(r"admit.?card|hall.?ticket|call.?letter",re.I)),
 ("answer_key",re.compile(r"answer.?key|response.?sheet",re.I)),
 ("scorecard",re.compile(r"score.?card|marks.?card",re.I)),
 ("cutoff",re.compile(r"cut.?off|cutoff",re.I)),
 ("merit_list",re.compile(r"merit.?list|rank.?list",re.I)),
 ("selection_list",re.compile(r"selection.?list|provisional.?select|final.?select|provisional.?list|final.?list|short.?list|shortlisted",re.I)),
 ("document_verification",re.compile(r"document.?verification",re.I)),
 ("result",re.compile(r"result|exam.?outcome",re.I)),
]

def classify(text):
    for name,pattern in RULES:
        if pattern.search(text or ""): return name
    return "result"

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
        combined=title+" "+links[0]
        candidates[key]={"id":key,"exam_name_hint":title[:240],"result_type":classify(combined),
          "official_url":links[0],"additional_official_urls":links[1:],
          "discovery_page":lead.get("discovery_url"),
          "first_detected_at":prior.get("first_detected_at",now),"last_seen_at":now,
          "status":prior.get("status","needs_review"),"verification_required":True,
          "review_note":"Confirm the official result, admit card or answer key publication, exam stage and date before publishing."}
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
    dst.write_text(json.dumps(payload,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(f"Result discovery: {len(candidates)} official-link candidate(s), {added} new; none auto-published.")
if __name__=="__main__": main()