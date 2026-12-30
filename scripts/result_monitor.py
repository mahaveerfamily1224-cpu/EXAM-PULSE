"""Official exam-result link discovery. Candidates are never auto-published."""
import hashlib, json, re, time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlparse
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

ROOT=Path(__file__).resolve().parents[1]
MAX_BYTES=3000000
TERMS=re.compile(r"\b(result|results|score.?card|merit.?list|selection.?list|provisional.?select|final.?select|cut.?off|cutoff|answer.?key|response.?sheet|admit.?card|hall.?ticket|call.?letter|document.?verification|short.?list|shortlisted|exam.?outcome)\b",re.I)
RULES=[
 ("admit_card",re.compile(r"admit.?card|hall.?ticket|call.?letter",re.I)),
 ("answer_key",re.compile(r"answer.?key|response.?sheet",re.I)),
 ("scorecard",re.compile(r"score.?card|marks.?card",re.I)),
 ("cutoff",re.compile(r"cut.?off|cutoff",re.I)),
 ("merit_list",re.compile(r"merit.?list|rank.?list",re.I)),
 ("selection_list",re.compile(r"selection.?list|provisional.?select|final.?select|short.?list|shortlisted",re.I)),
 ("document_verification",re.compile(r"document.?verification",re.I)),
 ("result",re.compile(r"result|exam.?outcome",re.I)),
]
class Links(HTMLParser):
 def __init__(self): super().__init__(); self.items=[]; self.current=None
 def handle_starttag(self,tag,attrs):
  if tag.lower()=="a": self.current={"href":dict(attrs).get("href",""),"text":[]}
 def handle_data(self,data):
  if self.current is not None:
   value=" ".join(data.split())
   if value: self.current["text"].append(value)
 def handle_endtag(self,tag):
  if tag.lower()=="a" and self.current is not None:
   self.items.append({"href":self.current["href"],"text":" ".join(self.current["text"]).strip()}); self.current=None

def allowed(url,domains):
 host=(urlparse(url).hostname or "").lower().rstrip(".")
 return bool(host) and any(host==d or host.endswith("."+d) for d in domains)

def classify(text):
 for name,pattern in RULES:
  if pattern.search(text): return name
 return "result"

def extract_html(source,html,checked_at,final_url=None):
 base=final_url or source.get("recruitment_url") or source.get("url")
 parser=Links(); parser.feed(html); out={}
 for link in parser.items:
  target=urljoin(base,link["href"])
  if urlparse(target).scheme!="https" or not allowed(target,source.get("domain_allowlist",[])): continue
  label=link["text"] or target.rsplit("/",1)[-1]
  combined=label+" "+target
  if not TERMS.search(combined): continue
  target=target.split("#",1)[0]
  digest=hashlib.sha256((source["id"]+"|"+target).encode()).hexdigest()[:20]
  out[digest]={"id":"result-"+digest,"source_id":source["id"],"source_name":source.get("name",source["id"]),
   "exam_name_hint":label[:240],"result_type":classify(combined),"official_url":target,
   "discovery_page":base,"first_detected_at":checked_at,"last_seen_at":checked_at,
   "status":"needs_review","verification_required":True,
   "review_note":"Official portal link detected. Verify exam, stage, publication date and result status before publishing."}
 return list(out.values())

def scan(source,checked_at,opener=urlopen):
 base=source.get("recruitment_url") or source.get("url") or ""
 domains=source.get("domain_allowlist",[])
 if urlparse(base).scheme!="https" or not allowed(base,domains): raise ValueError("URL outside HTTPS allowlist")
 last_error=None
 # Government portals can intermittently time out or throttle automated clients.
 # Retry only transient failures; never bypass 403/404 or the domain allowlist.
 for attempt in range(3):
  req=Request(base,headers={"User-Agent":"Mozilla/5.0 (compatible; EXAM-PULSE-ResultMonitor/1.1; official-notice-indexer)","Accept":"text/html,application/xhtml+xml"})
  try:
   with opener(req,timeout=20) as response:
    final=response.geturl()
    if urlparse(final).scheme!="https" or not allowed(final,domains): raise ValueError("Redirect outside allowlist")
    ctype=response.headers.get("Content-Type","").lower()
    if ctype and "html" not in ctype: raise ValueError("Portal is not HTML")
    html=response.read(MAX_BYTES).decode(response.headers.get_content_charset() or "utf-8","replace")
   return extract_html(source,html,checked_at,final)
  except HTTPError as exc:
   if exc.code not in {408,425,429,500,502,503,504} or attempt==2: raise
   last_error=exc
  except (URLError,TimeoutError,OSError) as exc:
   if attempt==2: raise
   last_error=exc
  time.sleep(1+attempt)
 raise last_error

def main():
 cfg=json.loads((ROOT/"sources/sources.json").read_text(encoding="utf-8"))
 sources=[s for s in cfg.get("sources",[]) if s.get("enabled") and s.get("source_type")=="official_portal"]
 path=ROOT/"data/result-review-queue.json"
 prior=json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
 existing={x["id"]:x for x in prior.get("candidates",[])}
 now=datetime.now(timezone.utc).isoformat(); errors=[]; scanned=0
 def run(source):
  try: return source,scan(source,now),None
  except Exception as exc: return source,[],type(exc).__name__+": "+str(exc)[:180]
 with ThreadPoolExecutor(max_workers=8) as pool:
  for source,candidates,error in pool.map(run,sources):
   if error: errors.append({"source_id":source.get("id"),"error":error}); continue
   scanned+=1
   for item in candidates:
    old=existing.get(item["id"],{})
    item["status"]=old.get("status","needs_review")
    item["first_detected_at"]=old.get("first_detected_at",item["first_detected_at"])
    item["review_note"]=old.get("review_note",item["review_note"])
    existing[item["id"]]=item
 payload={"schema_version":"1.0.0","generated_at":now,
  "scan_summary":{"configured_sources":len(sources),"sources_scanned":scanned,"sources_failed":len(errors),"candidate_links_total":len(existing)},
  "errors":errors,"candidates":sorted(existing.values(),key=lambda x:(x.get("last_seen_at",""),x["id"]),reverse=True),
  "note":"Discovery is not confirmation. Only manually verified records belong in published-results.json."}
 path.parent.mkdir(parents=True,exist_ok=True)
 path.write_text(json.dumps(payload,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
 print(f"Result scan: {scanned}/{len(sources)} official portals scanned; {len(errors)} failures; {len(existing)} review candidates. No results auto-published.")

if __name__=="__main__": main()
