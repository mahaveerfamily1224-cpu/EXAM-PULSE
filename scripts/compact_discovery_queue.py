"""Compact and deduplicate data/discovery-queue.json without dropping actionable leads."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT_NOISE = re.compile(
    r"(?is)\s*(?:function\s+mypopup|function\s+popup|window\.open|document\.write|javascript:).*$"
)
NOISE_TITLES = {
    "archive", "archives", "view all", "read more", "click here", "more",
    "home", "login", "download", "next", "previous", "back", "details",
    "view", "link", "here", "open", "pdf", "new",
}
OLD_YEAR_RE = re.compile(r"\b(201[0-9]|202[0-3])\b")
RECENT_YEAR_RE = re.compile(r"\b(202[4-9]|203[0-9])\b")
MAX_LINKS_PER_LEAD = 8


def clean_text(value, limit=None):
    cleaned = SCRIPT_NOISE.sub("", " ".join(str(value or "").split())).strip()
    if limit is not None and len(cleaned) > limit:
        cleaned = cleaned[:limit].rstrip()
    return cleaned


def is_noise_lead(lead):
    status = str(lead.get("status") or "").lower()
    if status in {"verified", "published"} or lead.get("verified_job_id"):
        return False
    title = clean_text(lead.get("title"))
    low = title.lower().strip(" .:-|,;")
    if not low or len(low) < 8 or low in NOISE_TITLES:
        return True
    if not lead.get("observed_application_end") and OLD_YEAR_RE.search(title) and not RECENT_YEAR_RE.search(title):
        return True
    return False


def dedupe_dicts_by_url(items, limit=MAX_LINKS_PER_LEAD):
    seen = set()
    out = []
    for item in items or []:
        url = str(item.get("url") or "").split("#", 1)[0].strip()
        if not url or url in seen:
            continue
        seen.add(url)
        cleaned = dict(item)
        cleaned["url"] = url
        if "label" in cleaned:
            cleaned["label"] = clean_text(cleaned.get("label"), limit=180)
        out.append(cleaned)
        if len(out) >= limit:
            break
    return out


def compact_checks(checks, keep_urls):
    by_key = {}
    for item in checks or []:
        url = str(item.get("url") or "").split("#", 1)[0].strip()
        if keep_urls and url not in keep_urls:
            continue
        key = (item.get("source_id"), url)
        prior = by_key.get(key)
        if prior and str(prior.get("checked_at") or "") >= str(item.get("checked_at") or ""):
            continue
        entry = {
            "url": url,
            "source_id": item.get("source_id"),
            "checked_at": item.get("checked_at"),
            "reachable": bool(item.get("reachable")),
            "http_status": item.get("http_status"),
        }
        note = clean_text(item.get("note"), limit=120)
        if note:
            entry["note"] = (
                "Reachable (status check only)"
                if entry["reachable"] and note.startswith("Reachable link on the configured")
                else note
            )
        by_key[key] = entry
    return list(by_key.values())


def lead_score(lead):
    status = str(lead.get("status") or "").lower()
    return (
        1 if status in {"verified", "published"} else 0,
        1 if lead.get("verified_job_id") else 0,
        1 if lead.get("observed_application_end") else 0,
        1 if status == "official_link_reachable" else 0,
        len(clean_text(lead.get("title"))),
    )


def compact_leads(leads):
    dropped_noise = 0
    deduped = 0
    best = {}
    order = []
    for raw in leads or []:
        if is_noise_lead(raw):
            dropped_noise += 1
            continue
        lead = dict(raw)
        lead["title"] = clean_text(lead.get("title"), limit=240)
        if lead.get("row_text"):
            lead["row_text"] = clean_text(lead.get("row_text"), limit=300)
        if lead.get("verification_note"):
            lead["verification_note"] = clean_text(lead.get("verification_note"), limit=160)
        link_limit = 20 if lead.get("observed_application_end") else MAX_LINKS_PER_LEAD
        lead["detected_official_links"] = dedupe_dicts_by_url(lead.get("detected_official_links"), limit=link_limit)
        if "detected_link_labels" in lead:
            lead["detected_link_labels"] = dedupe_dicts_by_url(lead.get("detected_link_labels"), limit=link_limit)
        keep_urls = {x["url"] for x in lead["detected_official_links"]}
        if "official_link_checks" in lead:
            lead["official_link_checks"] = compact_checks(lead.get("official_link_checks"), keep_urls)
        primary_url = lead["detected_official_links"][0]["url"] if lead["detected_official_links"] else ""
        key = (lead.get("source_id"), primary_url or lead.get("id"))
        if key not in best:
            best[key] = lead
            order.append(key)
        else:
            deduped += 1
            if lead_score(lead) > lead_score(best[key]):
                best[key] = lead
    result = sorted(
        (best[k] for k in order),
        key=lambda x: (x.get("last_seen_at") or "", x.get("id") or ""),
        reverse=True,
    )
    return result, {"input": len(leads or []), "output": len(result), "dropped_noise": dropped_noise, "deduped": deduped}


def main():
    path = ROOT / "data/discovery-queue.json"
    if not path.exists():
        print("No discovery queue found.")
        return
    before_bytes = path.stat().st_size
    payload = json.loads(path.read_text(encoding="utf-8"))
    leads, stats = compact_leads(payload.get("leads", []))
    payload["leads"] = leads
    rendered = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
    path.write_text(rendered, encoding="utf-8")
    after_bytes = path.stat().st_size
    print(
        f"Compacted discovery queue: {stats['input']} -> {stats['output']} leads "
        f"(dropped_noise={stats['dropped_noise']}, deduped={stats['deduped']}), "
        f"{before_bytes / 1024 / 1024:.2f} MB -> {after_bytes / 1024 / 1024:.2f} MB."
    )


if __name__ == "__main__":
    main()
