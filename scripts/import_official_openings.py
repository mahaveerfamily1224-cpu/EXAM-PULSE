"""Import structured, currently-open recruitments listed on the official IBPS portal.

The IBPS "Other Ongoing recruitments" table is itself an official recruitment
listing. Only rows with a public recruitment title, official registration URL,
and explicit start/end dates are imported. Internal promotions and non-job
notices are excluded. Unknown vacancy/qualification fields are never guessed.
"""
import json
import re
from datetime import date, datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlparse
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
IBPS_URL = "https://www.ibps.in/index.php/recruitment/"
DATE_RE = re.compile(r"\b(\d{1,2}-[A-Za-z]{3}-\d{4})\b")
EXCLUDED = re.compile(r"promotion|departmental|internal|result|interview|admit card|answer key|counselling", re.I)


class TableParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.rows, self.row, self.cell, self.anchor = [], None, None, None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "tr":
            self.row = {"cells": [], "links": []}
        elif tag in ("td", "th") and self.row is not None:
            self.cell = []
        elif tag == "a" and self.row is not None:
            self.anchor = {"href": attrs.get("href"), "text": []}

    def handle_data(self, data):
        value = " ".join(data.split())
        if not value:
            return
        if self.cell is not None:
            self.cell.append(value)
        if self.anchor is not None:
            self.anchor["text"].append(value)

    def handle_endtag(self, tag):
        if tag == "a" and self.anchor is not None:
            self.row["links"].append({"href": self.anchor["href"], "text": " ".join(self.anchor["text"]).strip()})
            self.anchor = None
        elif tag in ("td", "th") and self.cell is not None:
            self.row["cells"].append(" ".join(self.cell).strip())
            self.cell = None
        elif tag == "tr" and self.row is not None:
            self.rows.append(self.row)
            self.row = None


def allowed(url, domains):
    host = (urlparse(url).hostname or "").lower().rstrip(".")
    return urlparse(url).scheme == "https" and any(host == d or host.endswith("." + d) for d in domains)


SCRIPT_BLOCK = re.compile(r"(?is)<(script|style|noscript)\b[^>]*>.*?</\1>")
SCRIPT_NOISE = re.compile(r"(?is)\s*(?:function\s+mypopup|function\s+popup|window\.open|document\.write|javascript:).*$")


def parse_openings(html, source, today=None):
    import html as html_lib
    today = today or date.today()
    jobs = []
    rows = re.findall(r"(?is)<tr\b[^>]*>(.*?)</tr>", html)
    for row_html in rows:
        row_clean = SCRIPT_BLOCK.sub(" ", row_html)
        anchors = re.findall(r"""(?is)<a\b[^>]*href=["']([^"']+)["'][^>]*>(.*?)</a>""", row_clean)
        if not anchors:
            continue
        href, raw_title = anchors[0]
        title = re.sub(r"\s+", " ", html_lib.unescape(re.sub(r"<[^>]+>", " ", raw_title))).strip()
        title = SCRIPT_NOISE.sub("", title).strip(" :-|,.;")
        if not title or EXCLUDED.search(title):
            continue
        row_text = SCRIPT_NOISE.sub("", html_lib.unescape(re.sub(r"<[^>]+>", " ", row_clean)))
        dates = DATE_RE.findall(row_text)
        if len(dates) < 2:
            continue
        try:
            start = datetime.strptime(dates[0], "%d-%b-%Y").date()
            end = datetime.strptime(dates[1], "%d-%b-%Y").date()
        except ValueError:
            continue
        if end < today or end < start:
            continue
        apply_url = urljoin(IBPS_URL, href)
        if not allowed(apply_url, source.get("domain_allowlist", [])):
            continue
        upper = title.upper()
        if upper.startswith("SBI "):
            organization, category = "State Bank of India (SBI)", "banking"
        elif upper.startswith("SIDBI "):
            organization, category = "Small Industries Development Bank of India", "banking"
        elif upper.startswith("PSB "):
            organization, category = "Public Sector Banks", "banking"
        elif upper.startswith("MANIT "):
            organization, category = "Maulana Azad National Institute of Technology (MANIT)", "central"
        elif upper.startswith("IEB "):
            organization, category = "IEB", "central"
        else:
            organization, category = "Government / Public Sector Recruitment", "central"
        slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")[:72]
        jobs.append({
            "id": "ibps-" + slug,
            "organization": organization,
            "post_title": title,
            "region": "IN",
            "category": category,
            "source_id": "ibps",
            "source_type": "official",
            "notification_date": start.isoformat(),
            "official_notification_url": apply_url,
            "application_url": apply_url,
            "application_start": start.isoformat(),
            "application_end": end.isoformat(),
            "vacancies": None,
            "qualification_summary": "Post-wise educational qualification, age and experience criteria are provided in the linked official recruitment portal documents.",
            "qualification_level": "see official notification",
            "location": "All India",
            "selection_process": "As specified in the official recruitment notice",
            "status": "auto_published",
            "last_checked_at": datetime.now(timezone.utc).isoformat(),
            "publication_mode": "automatic",
            "summary_en": f"{title}. Applications are open until {end.strftime('%d %b %Y')}.",
            "summary_ta": f"{title} — விண்ணப்பிக்க கடைசி நாள் {end.strftime('%d-%m-%Y')}.",
            "data_note": "Imported from IBPS's official ongoing-recruitments table. Vacancy count and post-wise eligibility are not inferred; consult the linked official notice."
        })
    return jobs

def fetch_page():
    req = Request(IBPS_URL, headers={"User-Agent": "EXAM-PULSE/1.0 (+official recruitment feed)", "Accept": "text/html"})
    with urlopen(req, timeout=20) as response:
        if not allowed(response.geturl(), ["ibps.in"]):
            raise ValueError("IBPS redirected outside its official domain")
        if "html" not in response.headers.get("Content-Type", "").lower():
            raise ValueError("IBPS recruitment endpoint did not return HTML")
        return response.read(3_000_000).decode("utf-8", "replace")


def main():
    config = json.loads((ROOT / "sources/sources.json").read_text(encoding="utf-8"))
    source = next(x for x in config["sources"] if x["id"] == "ibps" and x.get("enabled"))
    if not allowed(IBPS_URL, source.get("domain_allowlist", [])):
        raise ValueError("IBPS source is not enabled/allowlisted")
    jobs_path = ROOT / "data/jobs.json"
    payload = json.loads(jobs_path.read_text(encoding="utf-8"))
    existing = payload.setdefault("jobs", [])
    imported = parse_openings(fetch_page(), source)
    by_url = {x.get("application_url"): x for x in existing if x.get("application_url")}
    added = updated = 0
    for item in imported:
        prior = by_url.get(item["application_url"])
        if prior:
            prior.update({k: item[k] for k in ("application_start", "application_end", "last_checked_at", "official_notification_url", "application_url")})
            if prior.get("status") not in ("rejected",):
                prior["status"] = "auto_published"
                prior["publication_mode"] = "automatic"
            updated += 1
        elif not any(x.get("id") == item["id"] for x in existing):
            existing.append(item)
            added += 1
    payload["generated_at"] = datetime.now(timezone.utc).isoformat()
    payload["last_source_check_at"] = payload["generated_at"]
    jobs_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"IBPS official openings: {len(imported)} current; {added} added, {updated} refreshed. No vacancy/eligibility guesses made.")


if __name__ == "__main__":
    main()
