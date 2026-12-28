"""Discover recruitment leads from Tamilanguide; never treat them as verified vacancies."""
import hashlib
import html
import json
import re
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urljoin, urlparse
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://tamilanguide.in/"
API = urljoin(SITE, "wp-json/wp/v2/posts?per_page=100&_embed=1&_fields=id,date,modified,slug,link,title,content,categories,tags,_embedded")
MAX_API_PAGES = 10
# Use ordinary browser-compatible request headers; do not bypass CAPTCHA,
# authentication, robots rules, or other access controls.
USER_AGENT = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
              "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
MAX_BYTES = 2_000_000

class LinksAndText(HTMLParser):
    def __init__(self):
        super().__init__(); self.links=[]; self.text=[]; self.anchors=[]; self.current_anchor=None; self.headings=[]; self.current_heading=None
    def handle_starttag(self, tag, attrs):
        if tag == "a":
            href = dict(attrs).get("href")
            if href:
                self.links.append(href)
                self.current_anchor={"href":href,"text":[]}
        if tag in {"h1","h2"}:
            self.current_heading=[]
    def handle_endtag(self, tag):
        if tag in {"h1","h2"} and self.current_heading is not None:
            heading=" ".join(self.current_heading).strip()
            if heading: self.headings.append(heading)
            self.current_heading=None
        if tag == "a" and self.current_anchor:
            self.anchors.append({"href":self.current_anchor["href"],"text":" ".join(self.current_anchor["text"]).strip()})
            self.current_anchor=None
    def handle_data(self, data):
        value = " ".join(data.split())
        if value:
            self.text.append(value)
            if self.current_anchor is not None: self.current_anchor["text"].append(value)
            if self.current_heading is not None: self.current_heading.append(value)

def get(url):
    req=Request(url, headers={
        "User-Agent": USER_AGENT,
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,application/json;q=0.8,*/*;q=0.7",
        "Accept-Language": "en-IN,en;q=0.9,ta;q=0.8",
        "Cache-Control": "no-cache",
    })
    try:
        with urlopen(req, timeout=25) as response:
            final=response.geturl()
            if urlparse(final).hostname not in {"tamilanguide.in","www.tamilanguide.in"}:
                raise ValueError("Tamilanguide redirected outside its configured domain")
            return response.read(MAX_BYTES).decode("utf-8", "replace")
    except HTTPError as exc:
        if exc.code == 403:
            raise PermissionError(
                "Tamilanguide returned HTTP 403 to a normal public-page request; "
                "the host is denying this runner. No access-control bypass attempted."
            ) from exc
        raise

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
    external=[]
    for href in parser.links:
        absolute=urljoin(link, html.unescape(href))
        if urlparse(absolute).scheme != "https": continue
        host=(urlparse(absolute).hostname or "").lower()
        if host not in {"tamilanguide.in","www.tamilanguide.in","whatsapp.com","chat.whatsapp.com","t.me","telegram.me","youtube.com","www.youtube.com","facebook.com","www.facebook.com"} and absolute not in external:
            external.append(absolute)
        source=allowed_official(absolute,sources)
        if source and absolute not in [x["url"] for x in official]:
            official.append({"url":absolute,"source_id":source["id"],"source_name":source["name"]})
    embedded=post.get("_embedded",{}).get("wp:term",[])
    category_names=[term.get("name","") for group in embedded for term in group if isinstance(term,dict) and term.get("name")]
    is_result=bool(re.search(r"(?i)result|score\\s*card|selection\\s*list|merit\\s*list|rank\\s*list", title+" "+" ".join(category_names)))
    slug=post.get("slug") or hashlib.sha256(link.encode()).hexdigest()[:16]
    lead_id="tg-"+re.sub(r"[^a-z0-9-]+","-",slug.lower()).strip("-")[:72]
    text=" ".join(parser.text)
    vacancy_match=re.search(r"(?i)(?:vacanc(?:y|ies)|posts?|காலிப்பணியிடங்கள்)\D{0,20}(\d[\d,]*)",text)
    date_match=re.search(r"(?i)(?:last date|closing date|இறுதி நாள்)\D{0,20}(\d{1,2}[./-]\d{1,2}[./-]\d{4})",text)
    qualification_match=re.search(r"(?i)(?:qualification|educational qualification|கல்வி தகுதி)\s*[:：-]\s*([^|.]{3,220})",text)
    return {"id":lead_id,"title":title,"discovery_source":"tamilanguide","discovery_url":link,
            "published_at":post.get("date"),"modified_at":post.get("modified"),"categories":category_names,"content_kind":"result" if is_result else "job_or_other","detected_official_links":official,
            "detected_external_links":external,"detected_link_labels":[{"url":urljoin(link,html.unescape(a["href"])),"label":a["text"]} for a in parser.anchors if urlparse(urljoin(link,html.unescape(a["href"]))).scheme=="https"],
            "extracted_text":text[:3500],
            "vacancies_hint":int(vacancy_match.group(1).replace(",","")) if vacancy_match else None,
            "last_date_hint":date_match.group(1) if date_match else None,
            "qualification_hint":qualification_match.group(1).strip() if qualification_match else None,
            "status":"detected",
            "verification_note":"Tamilanguide is a discovery source only. The linked recruiting authority is the primary source; read its notice for dates and eligibility.",
            "last_seen_at":checked_at}

def rest_posts():
    """Read public WordPress posts page-by-page, respecting access responses."""
    posts=[]
    for page in range(1,MAX_API_PAGES+1):
        req=Request(API+f"&page={page}",headers={
            "User-Agent":USER_AGENT,
            "Accept":"application/json",
            "Accept-Language":"en-IN,en;q=0.9,ta;q=0.8"
        })
        with urlopen(req,timeout=25) as response:
            final=response.geturl()
            if urlparse(final).hostname not in {"tamilanguide.in","www.tamilanguide.in"}:
                raise ValueError("WordPress API redirected outside its configured domain")
            payload=json.loads(response.read(MAX_BYTES).decode("utf-8","replace"))
            total_pages=response.headers.get("X-WP-TotalPages")
        if not isinstance(payload,list):
            raise ValueError("WordPress API response was not a post list")
        posts.extend(payload)
        if total_pages:
            if page>=min(int(total_pages),MAX_API_PAGES): break
        elif len(payload)<100:
            break
    print(f"WordPress REST pagination: {len(posts)} posts collected (maximum {MAX_API_PAGES} pages).")
    return posts

def rss_posts():
    posts=[]
    for feed_url in (urljoin(SITE,"feed/"),urljoin(SITE,"category/tn-govt-jobs/feed/"),urljoin(SITE,"category/central-govt-jobs/feed/")):
        try:
            root=ET.fromstring(get(feed_url))
            for item in root.findall(".//item"):
                title=item.findtext("title") or ""
                link=item.findtext("link") or ""
                pub=item.findtext("pubDate")
                desc=item.findtext("description") or ""
                encoded=item.find("{http://purl.org/rss/1.0/modules/content/}encoded") or ""
                content=encoded or desc
                if link and "tamilanguide.in" in (urlparse(link).hostname or ""):
                    posts.append({"slug":urlparse(link).path.strip("/"),"link":link,"title":{"rendered":title},"content":{"rendered":content},"date":pub})
        except Exception as exc:
            print(f"RSS unavailable at {feed_url}: {type(exc).__name__}")
    return posts

def sitemap_posts():
    posts=[]
    candidates=(urljoin(SITE,"wp-sitemap-posts-post-1.xml"),urljoin(SITE,"post-sitemap.xml"),urljoin(SITE,"sitemap_index.xml"),urljoin(SITE,"sitemap.xml"))
    for sitemap in candidates:
        try:
            root=ET.fromstring(get(sitemap))
            locs=[(node.text or "").strip() for node in root.iter() if node.tag.endswith("loc")]
            nested=[u for u in locs if "sitemap" in u.lower() and u.endswith(".xml")]
            if nested:
                for child in nested[:8]:
                    try:
                        cr=ET.fromstring(get(child))
                        locs.extend((n.text or "").strip() for n in cr.iter() if n.tag.endswith("loc"))
                    except Exception: pass
            for url in locs:
                host=(urlparse(url).hostname or "").lower()
                path=urlparse(url).path.lower()
                if host not in {"tamilanguide.in","www.tamilanguide.in"} or not path.strip("/") or any(x in path for x in ("/category/","/tag/","/author/","/page/")): continue
                slug=path.strip("/").split("/")[-1]
                posts.append({"slug":slug,"link":url,"title":{"rendered":slug.replace("-"," ").title()},"content":{"rendered":""},"date":None})
            if posts: break
        except Exception as exc:
            print(f"Sitemap unavailable at {sitemap}: {type(exc).__name__}")
    # Fetch a bounded set of individual pages; each becomes a lead, never a published vacancy.
    enriched=[]
    for post in posts[:80]:
        try:
            page=get(post["link"]); parser=LinksAndText(); parser.feed(page)
            post["content"]={"rendered":page}
            if parser.text: post["title"]={"rendered":parser.text[0]}
            enriched.append(post)
        except Exception as exc:
            print(f"Skipping sitemap page {post['link']}: {type(exc).__name__}")
    return enriched

def fallback_posts():
    posts=rss_posts()
    if posts: return posts
    posts=sitemap_posts()
    if posts: return posts
    # Last fallback: public homepage links.
    parser=LinksAndText(); parser.feed(get(SITE))
    urls=[]
    for href in parser.links:
        absolute=urljoin(SITE,html.unescape(href))
        host=(urlparse(absolute).hostname or "").lower()
        if host in {"tamilanguide.in","www.tamilanguide.in"} and absolute.rstrip("/") != SITE.rstrip("/") and absolute not in urls:
            urls.append(absolute)
    result=[]
    for url in urls[:60]:
        try:
            page=get(url); p=LinksAndText(); p.feed(page)
            title=p.text[0] if p.text else urlparse(url).path.strip("/")
            result.append({"slug":urlparse(url).path.strip("/"),"link":url,"title":{"rendered":title},"content":{"rendered":page},"date":None})
        except Exception as exc:
            print(f"Skipping Tamilanguide page {url}: {type(exc).__name__}")
    return result


class TableArticleLinks(HTMLParser):
    """Collect same-site article links found inside recruitment listing tables."""
    def __init__(self):
        super().__init__()
        self.table_depth = 0
        self.links = []
    def handle_starttag(self, tag, attrs):
        if tag == "table":
            self.table_depth += 1
        elif tag == "a" and self.table_depth:
            href = dict(attrs).get("href")
            if href:
                self.links.append(href)
    def handle_endtag(self, tag):
        if tag == "table" and self.table_depth:
            self.table_depth -= 1

def listing_table_posts():
    """Supplement WordPress API posts with article links shown in current listing tables."""
    listing_pages = [SITE] + [urljoin(SITE, f"page/{n}/") for n in range(2, 9)]
    listing_pages += [urljoin(SITE, "tn-govt-jobs-2019-2020/"),
                      urljoin(SITE, "govt-jobs-apply-link/")]
    article_urls = []
    for listing_url in listing_pages:
        try:
            parser = TableArticleLinks()
            parser.feed(get(listing_url))
            for href in parser.links:
                absolute = urljoin(listing_url, html.unescape(href))
                parsed = urlparse(absolute)
                host = (parsed.hostname or "").lower()
                path = parsed.path.strip("/")
                if (parsed.scheme == "https"
                    and host in {"tamilanguide.in", "www.tamilanguide.in"}
                    and path and "/" not in path
                    and not path.lower().startswith(("page-", "category-", "tag-"))
                    and absolute not in article_urls):
                    article_urls.append(absolute)
        except Exception as exc:
            print(f"Listing page unavailable {listing_url}: {type(exc).__name__}")
    posts = []
    for article_url in article_urls[:180]:
        try:
            page = get(article_url)
            parser = LinksAndText()
            parser.feed(page)
            title = parser.text[0] if parser.text else urlparse(article_url).path.strip("/")
            posts.append({
                "slug": urlparse(article_url).path.strip("/"),
                "link": article_url,
                "title": {"rendered": title},
                "content": {"rendered": page},
                "date": None
            })
        except Exception as exc:
            print(f"Skipping listing article {article_url}: {type(exc).__name__}")
    return posts

def main():
    checked=datetime.now(timezone.utc).isoformat()
    sources=official_sources()
    fetch_error=None
    try:
        posts=rest_posts(); method="wordpress-rest-api+listing-tables"
        # The REST endpoint can omit archive-table listings. Supplement it with
        # same-domain article links embedded in current and paginated job tables.
        table_posts=listing_table_posts()
        by_url={x.get("link"):x for x in posts if x.get("link")}
        for item in table_posts:
            by_url.setdefault(item["link"],item)
        posts=list(by_url.values())
        print(f"Listing-table supplement found {len(table_posts)} article pages.")
    except Exception as exc:
        print(f"WordPress API unavailable ({type(exc).__name__}); trying public listing HTML.")
        try:
            posts=fallback_posts()+listing_table_posts(); method="public-html-fallback+listing-tables"
        except Exception as fallback_exc:
            posts=[]; method="source-blocked"
            fetch_error = (
                f"Tamilanguide REST and public-page fallback unavailable: {fallback_exc}. "
                "Existing queue preserved; retry next scheduled run. "
                "If the host continues returning 403, use an approved feed/API or request allowlisting from the site owner."
            )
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
            # Preserve terminal decisions; all other leads remain eligible for automatic import.
            lead["status"]=prior.get("status","detected")
            lead["reviewer_notes"]=prior.get("reviewer_notes","")
            lead["verified_job_id"]=prior.get("verified_job_id")
            if prior.get("status") in {"published","auto_published","rejected","expired","closed"}:
                lead["status"]=prior["status"]
        else: added+=1
        existing[lead["id"]]=lead
    leads=sorted(existing.values(),key=lambda x:(x.get("published_at") or "",x["id"]),reverse=True)
    payload={"schema_version":"1.0.0","generated_at":checked,"discovery_method":method,"fetch_error":fetch_error,"leads":leads}
    path.write_text(json.dumps(payload,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(f"Tamilanguide discovery via {method}: {len(posts)} posts scanned, {added} new leads, {sum(bool(x.get('detected_external_links')) for x in leads)} leads have external recruitment links. Ready for automatic import.")

if __name__=="__main__": main()
