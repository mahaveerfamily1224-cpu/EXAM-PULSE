"""Parse the official URL from an EXAM PULSE AI intake issue."""
import argparse
import json
import re
from pathlib import Path
from urllib.parse import urlparse


def parse_issue(payload):
    issue = payload.get("issue") or {}
    title = str(issue.get("title") or "")
    body = str(issue.get("body") or "").replace("\r\n", "\n").replace("\r", "\n")
    if not title.startswith("[AI Intake] "):
        raise ValueError("Issue title is not an EXAM PULSE AI intake request.")
    match = re.search(r"(?im)^###\s+Official job URL[ \t]*\n+(?:\s*\n)*([^\n]+)", body)
    if not match:
        raise ValueError("Official job URL field is missing from the issue.")
    url = match.group(1).strip()
    if url.startswith("<") and url.endswith(">"):
        url = url[1:-1].strip()
    parsed = urlparse(url)
    if parsed.scheme != "https" or not p_host(parsed) or parsed.username or parsed.password:
        raise ValueError("Only public HTTPS URLs without embedded credentials are accepted.")
    if any(ch.isspace() for ch in url):
        raise ValueError("The submitted URL contains whitespace.")
    source_match = re.search(r"(?im)^###\s+Source ID \(optional\)[ \t]*\n+(?:\s*\n)*([^\n]+)", body)
    source_id = source_match.group(1).strip() if source_match else ""
    if source_id.lower().startswith(("leave blank", "_no response_")):
        source_id = ""
    if source_id and not re.fullmatch(r"[A-Za-z0-9_-]{1,80}", source_id):
        raise ValueError("Source ID contains unsupported characters.")
    return url, source_id


def p_host(parsed):
    return bool(parsed.hostname)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--event", required=True)
    parser.add_argument("--github-output", required=True)
    args = parser.parse_args()
    payload = json.loads(Path(args.event).read_text(encoding="utf-8"))
    url, source_id = parse_issue(payload)
    with open(args.github_output, "a", encoding="utf-8") as output:
        output.write(f"official_url={url}\n")
        output.write(f"source_id={source_id}\n")
    print("Accepted one HTTPS recruitment URL from the AI intake issue.")


if __name__ == "__main__":
    main()
