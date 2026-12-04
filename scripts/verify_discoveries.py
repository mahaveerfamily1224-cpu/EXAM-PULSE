"""Check official links on discovery leads; facts still require a human reviewer."""
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen

ROOT=Path(__file__).resolve().parents[1]
UA="EXAM-PULSE-official-link-check/1.0"

def main():
    path=ROOT/"data/discovery-queue.json"
    payload=json.loads(path.read_text(encoding="utf-8")) if path.exists() else {"leads":[]}
    checked=datetime.now(timezone.utc).isoformat()
    for lead in payload.get("leads",[]):
        if lead.get("status") in {"rejected","published"}: continue
        results=[]
        for item in lead.get("detected_official_links",[]):
            url=item["url"]
            result={"url":url,"source_id":item["source_id"],"checked_at":checked,"reachable":False,"http_status":None,"content_type":None,"note":""}
            try:
                req=Request(url,headers={"User-Agent":UA,"Range":"bytes=0-1023"})
                with urlopen(req,timeout=20) as response:
                    final=response.geturl()
                    host=(urlparse(final).hostname or "").lower()
                    if urlparse(final).scheme!="https" or host!=urlparse(url).hostname:
                        raise ValueError("Redirect changed scheme or host; manual review required")
                    result["http_status"]=response.status
                    result["content_type"]=response.headers.get("Content-Type","")
                    result["reachable"]=200<=response.status<400
                    result["note"]="Reachable official-domain link. PDF/content and vacancy facts must be reviewed manually."
            except HTTPError as exc:
                result["http_status"]=exc.code; result["note"]="Official endpoint returned an HTTP error."
            except (URLError,TimeoutError,OSError,ValueError) as exc:
                result["note"]=type(exc).__name__+": "+str(exc)[:180]
            results.append(result)
        lead["official_link_checks"]=results
        if lead.get("status") not in {"verified","published","rejected"}:
            lead["status"]="needs_review" if not results or not any(x["reachable"] for x in results) else "official_link_reachable_review_required"
    payload["last_verification_check_at"]=checked
    path.write_text(json.dumps(payload,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    total=sum(len(x.get("official_link_checks",[])) for x in payload.get("leads",[]))
    passed=sum(x.get("reachable",False) for lead in payload.get("leads",[]) for x in lead.get("official_link_checks",[]))
    print(f"Checked {total} official links; {passed} reachable. No automatic factual verification or publishing performed.")

if __name__=="__main__": main()
