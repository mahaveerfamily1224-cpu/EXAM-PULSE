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
        super().__init__(); self.items=[]
    def handle_starttag(self, tag, attrs):
        if tag.lower() == "a":
            a=dict(attrs); href=a.get("href",""); label=" ".join(a.get("title","").split())
            if href: self.items.append((href,label))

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
        url=source["recruitment_url"]
        checked.append(source["id"])
        try:
            req=Request(url,headers={"User-Agent":"EXAM-PULSE-SourceChecker/1.0 (+manual-review-required)"})
            with urlopen(req,timeout=args.timeout) as response:
                body=response.read(2_000_000).decode(response.headers.get_content_charset() or "utf-8","replace")
                final_url=response.geturl()
            parser=Links(); parser.feed(body)
            allowed=set(source.get("domain_allowlist",[]))
            for href,label in parser.items:
                target=urljoin(final_url,href); host=(urlparse(target).hostname or "").lower()
                if host not in allowed and not any(host.endswith("."+d) for d in allowed): continue
                if KEYWORDS.search(label+" "+target):
                    found.append({"source_id":source["id"],"title":label or target,"url":target,"detected_at":datetime.now(timezone.utc).isoformat(),"status":"detected","verification_required":True})
        except Exception as exc:
            found.append({"source_id":source["id"],"url":url,"status":"source_check_failed","error":str(exc),"verification_required":True})
    output={"schema_version":"1.0.0","checked_at":datetime.now(timezone.utc).isoformat(),"checked_source_ids":checked,"candidates":found}
    dest=ROOT/args.out; dest.parent.mkdir(parents=True,exist_ok=True); dest.write_text(json.dumps(output,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print(f"Checked {len(checked)} sources; found {len(found)} candidate or failure records. Nothing was verified or published.")
if __name__=="__main__": main()
