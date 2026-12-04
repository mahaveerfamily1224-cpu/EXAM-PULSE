"""Discover recruitment leads from Tamilanguide; never treat them as verified vacancies."""
import hashlib
import html
import json
import re
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urljoin, urlparse
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://tamilanguide.in/"
API = urljoin(SITE, "wp-json/wp/v2/posts?per_page=100&_fields=id,date,slug,link,title,content")
USER_AGENT = "EXAM-PULSE-recruitment-discovery/1.0 (+https://github.com/mahaveerfamily1224-cpu/EXAM-PULSE)"
MAX_BYTES = 2_000_000

class LinksAndText(HTMLParser):
    def __init__(self):
        super().__init__(); self.links=[]; self.text=[]
    def handle_starttag(self, tag, attrs):
        if tag == "a":
            href = dict(attrs).get("href")
            if href: self.links.append(href)
    def handle_data(self, data):
        value = " ".join(data.split())
        if value: self.text.append(value)

def get(url):
    req=Request(url, headers={"User-Agent": USER_AGENT, "Accept":"application/json,text/html"})
    with urlopen(req, timeout=25) as response:
        final=response.geturl()
        if urlparse(final).hostname not in {"tamilanguide.in","www.tamilanguide.in"}:
            raise ValueError("Tamilanguide redirected outside its configured domain")
        return response.read(MAX_BYTES).decode("utf-8", "replace")

def official_sources():
    config=json.loads((ROOT/"sources/sources.json").read_text(encoding="utf-8"))
    return config["sources"]

def allowed_official(url, sources):
    host=(urlparse(url).hostname or "").lower().rstrip(".")
    for source in sources:
        if source.get("enabled") and any(host == d or host.endswith("."+d) for d in source.get("domain_allowlist", [])):
            return source
    return None

def parse_post(post, sources, checked_at):
    title=html.unescape(re.sub(r"<[^>]+>", "", post.get("title",{}).get("rendered",""))).strip()
    link=post.get("link","")
    content=post.get("content",{}).get("rendered","")
    parser=LinksAndText(); parser.feed(content)
    official=[]
    for href in parser.links:
        absolute=urljoin(link, html.unescape(href))
        if urlparse(absolute).scheme != "https": continue
        source=allowed_official(absolute,sources)
        if source and absolute not in [x["url"] for x in official]:
            official.append({"url":absolute,"source_id":source["id"],"source_name":source["name"]})
    slug=post.get("slug") or hashlib.sha256(link.encode()).hexdigest()[:16]
    lead_id="tg-"+re.sub(r"[^a-z0-9-]+","-",slug.lower()).strip("-")[:72]
    text=" ".join(parser.text)
    return {"id":lead_id,"title":title,"discovery_source":"tamilanguide","discovery_url":link,
            "published_at":post.get("date"),"detected_official_links":official,
            "extracted_text":text[:2500],"status":"needs_review",
            "verification_note":"Aggregator lead only. Confirm the official notice PDF, post names, vacancy count, eligibility, dates and application URL before creating a verified job record.",
            "last_seen_at":checked_at}

def rest_posts():
    payload=json.loads(get(API))
    if not isinstance(payload,list): raise ValueError("WordPress API response was not a post list")
    return payload

def fallback_posts():
    parser=LinksAndText(); parser.feed(get(SITE))
    urls=[]
    for href in parser.links:
        absolute=urljoin(SITE,html.unescape(href))
        host=(urlparse(absolute).hostname or "").lower()
        if host in {"tamilanguide.in","www.tamilanguide.in"} and absolute.rstrip("/") != SITE.rstrip("/") and absolute not in urls:
            urls.append(absolute)
    posts=[]
    for url in urls[:60]:
        try:
            page=get(url); p=LinksAndText(); p.feed(page)
            title=p.text[0] if p.text else urlparse(url).path.strip("/")
            posts.append({"slug":urlparse(url).path.strip("/"),"link":url,"title":{"rendered":title},"content":{"rendered":page},"date":None})
        except Exception as exc:
            print(f"Skipping Tamilanguide page {url}: {type(exc).__name__}")
    return posts

def main():
    checked=datetime.now(timezone.utc).isoformat()
    sources=official_sources()
    fetch_error=None
    try:
        posts=rest_posts(); method="wordpress-rest-api"
    except Exception as exc:
        print(f"WordPress API unavailable ({type(exc).__name__}); trying public listing HTML.")
        try:
            posts=fallback_posts(); method="public-html-fallback"
        except Exception as fallback_exc:
            posts=[]; method="source-blocked"
            fetch_error=f"Tamilanguide denied REST and public-page access ({type(fallback_exc).__name__}). Existing queue preserved; retry next run."
            print(fetch_error)
    path=ROOT/"data/discovery-queue.json"
    old=json.loads(path.read_text(encoding="utf-8")) if path.exists() else {"leads":[]}
    existing={x["id"]:x for x in old.get("leads",[])}
    added=0
    for post in posts:
        lead=parse_post(post,sources,checked)
        if not lead["title"] or not lead["discovery_url"]: continue
        prior=existing.get(lead["id"])
        if prior:
            # Preserve reviewer status and notes while refreshing the discovery observations.
            lead["status"]=prior.get("status","needs_review")
            lead["reviewer_notes"]=prior.get("reviewer_notes","")
            lead["verified_job_id"]=prior.get("verified_job_id")
            if prior.get("status") in {"verified","published","rejected"}:
                lead["status"]=prior["status"]
        else: added+=1
        existing[lead["id"]]=lead
    leads=sorted(existing.values(),key=lambda x:(x.get("published_at") or "",x["id"]),reverse=True)
    payload={"schema_version":"1.0.0","generated_at":checked,"discovery_method":method,"fetch_error":fetch_error,"leads":leads}
    path.write_text(json.dumps(payload,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(f"Tamilanguide discovery via {method}: {len(posts)} posts scanned, {added} new leads, {sum(bool(x['detected_official_links']) for x in leads)} leads have allowlisted official links. No lead auto-published.")

if __name__=="__main__": main()
