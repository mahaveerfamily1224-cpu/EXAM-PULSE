"""Discover notice rows from configured official recruitment portals."""
import hashlib, json, re, time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlparse
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

ROOT=Path(__file__).resolve().parents[1]
WORDS=re.compile(r"recruitment|vacanc|notification|advertisement|career|apply|application|job opening|post.?wise|direct.?recruitment",re.I)
NOISE=re.compile(r"result|admit.?card|call.?letter|answer.?key|short.?listed|selection.?list|interview.?schedule|question.?paper|syllabus|archive|annual.?report|budget|tender",re.I)
DATE=r"(?:\d{1,2}[-/. ](?:[A-Za-z]{3,9}|\d{1,2})[-/. ,]+\d{2,4}|(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:tember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)\s+\d{1,2},?\s+\d{4}|\d{4}-\d{2}-\d{2})"

class Parser(HTMLParser):
    IGNORED_TAGS = {"script", "style", "noscript"}

    def __init__(self):
        super().__init__(); self.items=[]; self.current=None; self.row_depth=0; self.row_text=[]; self.row_anchors=[]; self.all_text=[]; self.ignored_depth=0
    def handle_starttag(self,tag,attrs):
        tag=tag.lower()
        if tag in self.IGNORED_TAGS:
            self.ignored_depth+=1; return
        if self.ignored_depth: return
        if tag=="tr":
            self.row_depth=1; self.row_text=[]; self.row_anchors=[]
        if tag=="a":
            self.current={"href":dict(attrs).get("href"),"text":[]}
    def handle_data(self,data):
        if self.ignored_depth: return
        value=" ".join(data.split())
        if not value: return
        self.all_text.append(value)
        if self.current: self.current["text"].append(value)
        if self.row_depth: self.row_text.append(value)
    def handle_endtag(self,tag):
        tag=tag.lower()
        if tag in self.IGNORED_TAGS:
            if self.ignored_depth: self.ignored_depth-=1
            return
        if self.ignored_depth: return
        if tag=="a" and self.current is not None:
            anchor={"href":self.current["href"],"text":" ".join(self.current["text"]).strip()}
            if anchor["href"]:
                if self.row_depth: self.row_anchors.append(anchor)
                else: self.items.append({**anchor,"row_text":anchor["text"],"row_links":[anchor]})
            self.current=None
        if tag=="tr" and self.row_depth:
            full_text=" ".join(self.row_text).strip()
            full_links=list(self.row_anchors)
            for anchor in self.row_anchors:
                self.items.append({**anchor,"row_text":full_text,"row_links":full_links})
            self.row_depth=0; self.row_text=[]; self.row_anchors=[]

def allowed(url,domains):
    host=(urlparse(url).hostname or "").lower().rstrip(".")
    return bool(host) and any(host==d or host.endswith("."+d) for d in domains)

def parse_date(value):
    from datetime import date
    value=(value or "").strip()
    for fmt in ("%d-%b-%Y","%d-%B-%Y","%d %b %Y","%d %B %Y","%B %d %Y","%b %d %Y","%d/%m/%Y","%d-%m-%Y","%d.%m.%Y","%Y-%m-%d","%d/%m/%y"):
        try: return datetime.strptime(value,fmt).date().isoformat()
        except ValueError: pass
    return None

def row_dates(text):
    end_patterns=(rf"(?:last date(?: for (?:submission|application))?|closing date|application closes|apply before)\D{{0,35}}({DATE})",
                  rf"({DATE})\s*(?:is the )?last date")
    start_patterns=(rf"(?:opening date|application start(?:s)?|start date)\D{{0,35}}({DATE})",)
    def find(patterns):
        for pattern in patterns:
            m=re.search(pattern,text,re.I)
            if m:
                parsed=parse_date(m.group(1))
                if parsed: return parsed
        return None
    return find(start_patterns),find(end_patterns)

def extract_candidates(source,page_html,checked_at):
    p=Parser(); p.feed(page_html); out={}
    base=source.get("recruitment_url") or source.get("url")
    for a in p.items:
        if not a["href"]: continue
        url=urljoin(base,a["href"]); parsed=urlparse(url)
        if parsed.scheme!="https" or not allowed(url,source.get("domain_allowlist",[])): continue
        row_text=a.get("row_text","")
        anchor_text=a.get("text","")
        context=(row_text+" "+anchor_text+" "+parsed.path).strip()
        if NOISE.search(context) and not re.search(r"recruitment|vacanc|advertisement",context,re.I): continue
        focused=any(term in base.lower() for term in ("notification","recruitment","career","vacanc"))
        is_document=parsed.path.lower().endswith((".pdf",".doc",".docx"))
        if not WORDS.search(context) and not (focused and is_document): continue
        links=[]
        for item in a.get("row_links",[]):
            target=urljoin(base,item.get("href") or "")
            if urlparse(target).scheme=="https" and allowed(target,source.get("domain_allowlist",[])):
                links.append({"url":target.split("#",1)[0],"label":item.get("text","")})
        if not any(x["url"]==url.split("#",1)[0] for x in links):
            links.append({"url":url.split("#",1)[0],"label":anchor_text})
        start,end=row_dates(row_text)
        url=url.split("#",1)[0]
        digest=hashlib.sha256((source["id"]+"|"+url).encode()).hexdigest()[:20]
        out[digest]={"id":"official-"+digest,"title":row_text[:240] or anchor_text[:240],
          "discovery_source":"official_portal_monitor","source_id":source["id"],"discovery_url":base,
          "row_text":row_text[:1200],"detected_official_links":[{"url":x["url"],"source_id":source["id"],"source_name":source.get("name",source["id"])} for x in links],
          "detected_link_labels":links,"observed_application_start":start,"observed_application_end":end,
          "status":"detected","verification_note":"Discovered on a configured official portal. Check the linked official notice for full eligibility and instructions.",
          "last_seen_at":checked_at}
    return list(out.values())

def fetch(source):
    url=source.get("recruitment_url") or source.get("url"); domains=source.get("domain_allowlist",[])
    if urlparse(url).scheme!="https" or not allowed(url,domains): raise ValueError("Configured URL outside HTTPS allowlist")
    last_error=None
    for attempt in range(3):
        req=Request(url,headers={"User-Agent":"Mozilla/5.0 (compatible; EXAM-PULSE-OfficialPortalDiscovery/1.2)","Accept":"text/html,application/xhtml+xml"})
        try:
            with urlopen(req,timeout=12) as r:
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


def fetch_resource(source,url):
    """Fetch an allowlisted official detail page or PDF without following off-domain redirects."""
    domains=source.get("domain_allowlist",[])
    if urlparse(url).scheme!="https" or not allowed(url,domains):
        raise ValueError("Detail URL outside HTTPS allowlist")
    req=Request(url,headers={"User-Agent":"Mozilla/5.0 (compatible; EXAM-PULSE-OfficialPortalDiscovery/1.3)","Accept":"text/html,application/xhtml+xml,application/pdf"})
    with urlopen(req,timeout=12) as response:
        final=response.geturl()
        if urlparse(final).scheme!="https" or not allowed(final,domains):
            raise ValueError("Detail redirect outside allowlist")
        body=response.read(5_000_000)
        ctype=response.headers.get("Content-Type","").lower()
        return final,ctype,body

def parse_pdf_text(body):
    """Extract selectable PDF text; scanned image-only PDFs are intentionally not OCR-guessed."""
    try:
        from pypdf import PdfReader
        import io
        reader=PdfReader(io.BytesIO(body))
        return "\n".join((page.extract_text() or "") for page in reader.pages[:35])
    except Exception as exc:
        print("PDF text extraction unavailable: "+type(exc).__name__)
        return ""

def parse_pdf_links(body, base_url):
    """Extract embedded official hyperlinks from selectable PDF annotations."""
    try:
        import io
        from pypdf import PdfReader
        reader=PdfReader(io.BytesIO(body))
        found=[]
        for page in reader.pages[:35]:
            for annotation in page.get("/Annots",[]) or []:
                item=annotation.get_object()
                action=item.get("/A")
                if action:
                    action=action.get_object() if hasattr(action,"get_object") else action
                    uri=action.get("/URI")
                    if uri:
                        found.append((str(item.get("/Contents") or ""),urljoin(base_url,str(uri))))
        return found
    except Exception as exc:
        print("PDF link extraction unavailable: "+type(exc).__name__)
        return []

def date_from_document(text):
    """Read explicit application start/end labels from official detail-page or PDF text."""
    normalized=" ".join((text or "").replace("\xa0"," ").split())
    patterns={
      "start":rf"(?:opening date|start(?:ing)? date of (?:online )?application|online application (?:starts|start date)|application start date)\D{{0,70}}({DATE})",
      "end":rf"(?:last date(?: for (?:submission|receipt of )?(?:online )?applications?)?|closing date|last date to apply|application closing date|apply online up to)\D{{0,90}}({DATE})"
    }
    def parse(value):
        value=value.strip().replace(",","")
        for fmt in ("%d-%b-%Y","%d-%B-%Y","%d %b %Y","%d %B %Y","%d/%m/%Y","%d-%m-%Y","%d.%m.%Y","%Y-%m-%d","%d/%m/%y"):
            try: return datetime.strptime(value,fmt).date().isoformat()
            except ValueError: pass
        return None
    found={}
    for key,pattern in patterns.items():
        match=re.search(pattern,normalized,re.I)
        found[key]=parse(match.group(1)) if match else None
    return found["start"],found["end"]

def detail_lead(source,detail_url,text,links,checked_at):
    start,end=date_from_document(text)
    if not end: return None
    safe=[]
    for label,url in links:
        clean=url.split("#",1)[0]
        if allowed(clean,source.get("domain_allowlist",[])):
            safe.append({"url":clean,"label":label})
    # The detail document itself is the notification destination when it is a PDF.
    if detail_url.lower().split("?",1)[0].endswith(".pdf") and allowed(detail_url,source.get("domain_allowlist",[])):
        if not any(x["url"]==detail_url for x in safe):
            safe.append({"url":detail_url.split("#",1)[0],"label":"Official recruitment notification PDF"})
    app=next((x for x in safe if re.search(r"apply|application|registration|register|online form|submit online",x["label"]+" "+x["url"],re.I)),None)
    notice=next((x for x in safe if re.search(r"notification|advertisement|notice|pdf|download",x["label"]+" "+x["url"],re.I)),None)
    if not app or not notice: return None
    title_match=re.search(r"(?i)(?:recruitment|engagement|appointment|vacancy|invites? applications?).{0,180}",text)
    title=(title_match.group(0) if title_match else source.get("name","Official recruitment notice"))
    title=" ".join(title.split())[:240]
    digest=hashlib.sha256((source["id"]+"|"+detail_url).encode()).hexdigest()[:20]
    return {"id":"official-"+digest,"title":title,"discovery_source":"official_portal_monitor",
      "source_id":source["id"],"discovery_url":source.get("recruitment_url") or source.get("url"),
      "row_text":text[:1600],"detected_official_links":[{"url":x["url"],"source_id":source["id"],"source_name":source.get("name",source["id"])} for x in safe],
      "detected_link_labels":safe,"observed_application_start":start,"observed_application_end":end,
      "status":"detected","verification_note":"Extracted from an official detail page or notification document. Applicants must verify the original notice.",
      "last_seen_at":checked_at}

def scan_source(source,checked_at):
    """Scan landing page, then follow a bounded set of same-authority detail/PDF links."""
    landing=fetch(source)
    leads=extract_candidates(source,landing,checked_at)
    parser=Parser(); parser.feed(landing)
    base=source.get("recruitment_url") or source.get("url")
    detail_urls=[]
    for item in parser.items:
        target=urljoin(base,item.get("href") or "").split("#",1)[0]
        label=item.get("text","")
        path=urlparse(target).path.lower()
        looks_detail=bool(re.search(r"recruit|vacanc|career|notification|advert|notice|application|apply|post|pdf|\\.pdf",label+" "+path,re.I))
        if looks_detail and allowed(target,source.get("domain_allowlist",[])) and target!=base and target not in detail_urls:
            detail_urls.append(target)
    detail_pages=pdfs=dates=0
    for target in detail_urls[:4]:
        try:
            final,ctype,body=fetch_resource(source,target)
            if "pdf" in ctype or final.lower().split("?",1)[0].endswith(".pdf"):
                pdfs+=1; text_value=parse_pdf_text(body)
                links=[(x.get("text",""),urljoin(base,x.get("href") or "")) for x in parser.items if x.get("href")]
                links.extend(parse_pdf_links(body,final))
            elif "html" in ctype or "text" in ctype or not ctype:
                detail_pages+=1
                html=body.decode("utf-8","replace")
                sub=Parser(); sub.feed(html); text_value=" ".join(sub.all_text)
                links=[(x.get("text",""),urljoin(base,x.get("href") or "")) for x in parser.items if x.get("href")]
                links.extend((x.get("text",""),urljoin(final,x.get("href") or "")) for x in sub.items if x.get("href"))
                # Include PDF/notice links from the page as notification destinations.
                for x in sub.items:
                    href=urljoin(final,x.get("href") or "")
                    if href.lower().split("?",1)[0].endswith(".pdf"):
                        links.append((x.get("text","Official notification PDF"),href))
            else:
                continue
            if text_value:
                lead=detail_lead(source,final,text_value,links,checked_at)
                if lead:
                    dates+=1; leads.append(lead)
        except Exception as exc:
            print(f"{source.get('id')}: detail fetch skipped ({type(exc).__name__})")
    unique={x["id"]:x for x in leads}
    print(f"{source.get('id')}: detail_pages={detail_pages}, pdfs_read={pdfs}, deadline_records={dates}")
    return list(unique.values())

def main():
    cfg=json.loads((ROOT/"sources/sources.json").read_text(encoding="utf-8"))
    path=ROOT/"data/discovery-queue.json"
    q=json.loads(path.read_text(encoding="utf-8")) if path.exists() else {"leads":[]}
    existing={x["id"]:x for x in q.get("leads",[])}; now=datetime.now(timezone.utc).isoformat()
    scanned=added=0; errors=[]
    sources=[s for s in cfg.get("sources",[]) if s.get("enabled") and s.get("source_type")=="official_portal"]
    def scan_one(args):
        source,checked_at=args
        try: return source,scan_source(source,checked_at),None
        except Exception as exc: return source,[],{"source_id":source.get("id"),"error":type(exc).__name__+": "+str(exc)[:160]}
    with ThreadPoolExecutor(max_workers=16) as pool:
        for source,leads,error in pool.map(scan_one,[(s,now) for s in sources]):
            if error:
                errors.append(error); print(f'{source.get("id")}: unavailable ({error["error"]})'); continue
            scanned+=1
            for lead in leads:
                prior=existing.get(lead["id"])
                if prior:
                    lead["status"]=prior.get("status","detected")
                    lead["reviewer_notes"]=prior.get("reviewer_notes","")
                    lead["verified_job_id"]=prior.get("verified_job_id")
                    if prior.get("status") in {"rejected","expired"}: lead["status"]=prior["status"]
                else: added+=1
                existing[lead["id"]]=lead
            print(f'{source["id"]}: {len(leads)} candidate notice links')
    q.update({"schema_version":"1.0.0","generated_at":now,
      "official_portal_scan":{"sources_scanned":scanned,"sources_configured":len(sources),"new_leads":added,"errors":errors},
      "leads":sorted(existing.values(),key=lambda x:(x.get("last_seen_at") or "",x["id"]),reverse=True)})
    path.write_text(json.dumps(q,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(f"Scanned {scanned}/{len(sources)} official portals; {added} new notice candidates queued.")
if __name__=="__main__": main()
