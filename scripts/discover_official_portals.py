"""Discover notice links directly from configured official recruitment portals; collect candidate notices for automatic publication."""
import hashlib, json, re, time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlparse
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

ROOT=Path(__file__).resolve().parents[1]
WORDS=re.compile(r"notification|recruitment|vacanc|advertisement|career|apply|examination|exam|corrigendum|short.?notice|selection|application|post.?wise|press.?release|direct.?recruitment|combined technical services|group.?[ivx]+",re.I)
class Parser(HTMLParser):
    def __init__(self): super().__init__(); self.items=[]; self.current=None; self.row_depth=0; self.row_text=[]
    def handle_starttag(self,tag,attrs):
        if tag=="tr": self.row_depth=1; self.row_text=[]
        if tag=="a": self.current={"href":dict(attrs).get("href"),"text":[]}
    def handle_data(self,data):
        s=" ".join(data.split())
        if not s: return
        if self.current: self.current["text"].append(s)
        if self.row_depth: self.row_text.append(s)
    def handle_endtag(self,tag):
        if tag=="a" and self.current is not None:
            self.items.append({"href":self.current["href"],"text":" ".join(self.current["text"]).strip(),"row_text":" ".join(self.row_text).strip()}); self.current=None
        if tag=="tr": self.row_depth=0; self.row_text=[]

def allowed(url,domains):
    host=(urlparse(url).hostname or "").lower().rstrip(".")
    return bool(host) and any(host==d or host.endswith("."+d) for d in domains)

def extract_candidates(source,page_html,checked_at):
    p=Parser(); p.feed(page_html); out={}
    base=source.get("recruitment_url") or source.get("url")
    for a in p.items:
        if not a["href"]: continue
        url=urljoin(base,a["href"]); parsed=urlparse(url)
        if parsed.scheme!="https" or not allowed(url,source.get("domain_allowlist",[])): continue
        row_text=a.get("row_text","")
        label=row_text or a["text"] or parsed.path.rsplit("/",1)[-1] or "Official portal notice"
        focused_notifications=any(term in base.lower() for term in ("notification","recruitment","career","press_release","press-release","pressrelease"))
        is_document=parsed.path.lower().endswith((".pdf",".doc",".docx"))
        if not WORDS.search(label+" "+parsed.path) and not (focused_notifications and is_document): continue
        url=url.split("#",1)[0]
        digest=hashlib.sha256((source["id"]+"|"+url).encode()).hexdigest()[:20]
        out[digest]={"id":"official-"+digest,"title":label[:240],"discovery_source":"official_portal_monitor",
          "source_id":source["id"],"discovery_url":base,
          "detected_official_links":[{"url":url,"source_id":source["id"],"source_name":source.get("name",source["id"])}],
          "status":"detected","verification_note":"Discovered on a configured official portal. EXAM PULSE does not manually authenticate this listing; follow the official notice link for dates, eligibility and application instructions.",
          "last_seen_at":checked_at}
    return list(out.values())

def fetch(source):
    url=source.get("recruitment_url") or source.get("url"); domains=source.get("domain_allowlist",[])
    if urlparse(url).scheme!="https" or not allowed(url,domains): raise ValueError("Configured URL outside HTTPS allowlist")
    # Retry transient network failures only; never bypass 403/404 or domain allowlists.
    last_error=None
    for attempt in range(3):
        req=Request(url,headers={"User-Agent":"Mozilla/5.0 (compatible; EXAM-PULSE-OfficialPortalDiscovery/1.1)","Accept":"text/html,application/xhtml+xml"})
        try:
            with urlopen(req,timeout=22) as r:
                if urlparse(r.geturl()).scheme!="https" or not allowed(r.geturl(),domains): raise ValueError("Redirect outside allowlist")
                if "html" not in r.headers.get("Content-Type","").lower(): raise ValueError("Not an HTML page")
                return r.read(3_000_000).decode("utf-8","replace")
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
    path=ROOT/"data/discovery-queue.json"
    q=json.loads(path.read_text(encoding="utf-8")) if path.exists() else {"leads":[]}
    existing={x["id"]:x for x in q.get("leads",[])}; now=datetime.now(timezone.utc).isoformat()
    scanned=added=0; errors=[]
    sources=[s for s in cfg.get("sources",[]) if s.get("enabled") and s.get("source_type")=="official_portal"]

    def scan_one(args):
        source, checked_at = args
        try:
            return source, extract_candidates(source, fetch(source), checked_at), None
        except Exception as exc:
            return source, [], {"source_id":source.get("id"),"error":type(exc).__name__+": "+str(exc)[:160]}

    # Scan all enabled official portals concurrently; per-source timeouts prevent one slow government site from blocking the full scan.
    with ThreadPoolExecutor(max_workers=8) as pool:
        results = pool.map(scan_one, [(source, now) for source in sources])
        for source, leads, error in results:
            if error:
                errors.append(error)
                print(f'{source.get("id")}: unavailable ({error["error"]})')
                continue
            scanned += 1
            for lead in leads:
                prior=existing.get(lead["id"])
                if prior:
                    lead["status"]=prior.get("status","needs_review")
                    lead["reviewer_notes"]=prior.get("reviewer_notes","")
                    lead["verified_job_id"]=prior.get("verified_job_id")
                    if prior.get("status") in {"verified","published","rejected"}: lead["status"]=prior["status"]
                else: added+=1
                existing[lead["id"]]=lead
            print(f'{source["id"]}: {len(leads)} candidate notice links')
    q.update({"schema_version":"1.0.0","generated_at":now,
      "official_portal_scan":{"sources_scanned":scanned,"sources_configured":len(sources),"new_leads":added,"errors":errors},
      "leads":sorted(existing.values(),key=lambda x:(x.get("last_seen_at") or "",x["id"]),reverse=True)})
    path.write_text(json.dumps(q,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(f"Scanned {scanned}/{len(sources)} official portals; {added} new notice candidates queued for automatic processing.")
if __name__=="__main__": main()
