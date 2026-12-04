"""Discover possible recruitment links. Detection is never verification."""
import argparse, json, re
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlparse
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
KEYWORDS = re.compile(r"(recruit|vacanc|career|notification|advertisement|apply|employment|result|admit.?card)", re.I)

class Links(HTMLParser):
    def __init__(self):
        super().__init__(); self.items=[]; self.current=None
    def handle_starttag(self, tag, attrs):
        if tag.lower()=="a":
            attrs=dict(attrs); self.current={"href":attrs.get("href",""),"text":attrs.get("title","")}
    def handle_data(self, data):
        if self.current is not None: self.current["text"] += " " + data
    def handle_endtag(self, tag):
        if tag.lower()=="a" and self.current is not None:
            if self.current["href"]: self.items.append((self.current["href"]," ".join(self.current["text"].split())))
            self.current=None

def allowed_host(host, domains):
    host=(host or "").lower().rstrip(".")
    return any(host==d or host.endswith("."+d) for d in domains)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--sources",default="sources/sources.json")
    ap.add_argument("--out",default="data/detected.json")
    ap.add_argument("--timeout",type=int,default=20)
    args=ap.parse_args()
    config=json.loads((ROOT/args.sources).read_text(encoding="utf-8"))
    found=[]; checked=[]
    for source in config["sources"]:
        if not source.get("enabled"): continue
        url=source["recruitment_url"]; checked.append(source["id"])
        try:
            req=Request(url,headers={"User-Agent":"EXAM-PULSE-SourceChecker/1.0 (+manual-review-required)"})
            with urlopen(req,timeout=args.timeout) as response:
                body=response.read(2_000_000).decode(response.headers.get_content_charset() or "utf-8","replace")
                final_url=response.geturl()
            domains=source.get("domain_allowlist",[])
            if not allowed_host(urlparse(final_url).hostname,domains):
                raise ValueError("Redirected outside the source's domain allowlist")
            parser=Links(); parser.feed(body)
            for href,label in parser.items:
                target=urljoin(final_url,href); parsed=urlparse(target)
                if parsed.scheme!="https" or not allowed_host(parsed.hostname,domains): continue
                if KEYWORDS.search(label+" "+target):
                    found.append({"source_id":source["id"],"title":label or target,"url":target,"detected_at":datetime.now(timezone.utc).isoformat(),"status":"detected","verification_required":True})
        except Exception as exc:
            found.append({"source_id":source["id"],"url":url,"status":"source_check_failed","error":str(exc),"verification_required":True})
    output={"schema_version":"1.0.0","checked_at":datetime.now(timezone.utc).isoformat(),"checked_source_ids":checked,"candidates":found}
    dest=ROOT/args.out; dest.parent.mkdir(parents=True,exist_ok=True); dest.write_text(json.dumps(output,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(f"Checked {len(checked)} sources; found {len(found)} candidate or failure records. Nothing was verified or published.")
if __name__=="__main__": main()
