"""Parse the official URL and optional GitHub issue PDF attachment."""
import argparse
import json
import re
from pathlib import Path
from urllib.parse import urlparse


ATTACHMENT_RE = re.compile(
    r"https://github\.com/user-attachments/(?:assets|files)/[^\s)<>\"']+",
    re.IGNORECASE,
)


def parse_issue_details(payload):
    issue = payload.get("issue") or {}
    title = str(issue.get("title") or "")
    body = str(issue.get("body") or "")
    if not title.startswith("[AI Intake] "):
        raise ValueError("Issue title is not an EXAM PULSE AI intake request.")
    match = re.search(r"(?im)^###\s+Official job URL\s*\n+([^\n]+)", body)
    if not match:
        raise ValueError("Official job URL field is missing from the issue.")
    url = match.group(1).strip()
    parsed = urlparse(url)
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError("Only public HTTPS URLs without embedded credentials are accepted.")
    if any(ch.isspace() for ch in url):
        raise ValueError("The submitted URL contains whitespace.")
    source_match = re.search(r"(?im)^###\s+Source ID \(optional\)\s*\n+([^\n]+)", body)
    source_id = source_match.group(1).strip() if source_match else ""
    if source_id.lower().startswith("leave blank"):
        source_id = ""
    if source_id and not re.fullmatch(r"[A-Za-z0-9_-]{1,80}", source_id):
        raise ValueError("Source ID contains unsupported characters.")
    attachment_match = ATTACHMENT_RE.search(body)
    attachment_url = attachment_match.group(0).rstrip(".,;]") if attachment_match else ""
    if attachment_url:
        attachment = urlparse(attachment_url)
        if (attachment.scheme != "https" or attachment.hostname != "github.com"
                or not re.match(r"^/user-attachments/(?:assets|files)/", attachment.path)):
            raise ValueError("PDF attachment must be a GitHub issue attachment URL.")
    return url, source_id, attachment_url


def parse_issue(payload):
    url, source_id, _ = parse_issue_details(payload)
    return url, source_id


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--event", required=True)
    parser.add_argument("--github-output", required=True)
    args = parser.parse_args()
    payload = json.loads(Path(args.event).read_text(encoding="utf-8"))
    url, source_id, attachment_url = parse_issue_details(payload)
    with open(args.github_output, "a", encoding="utf-8") as output:
        output.write(f"official_url={url}\n")
        output.write(f"source_id={source_id}\n")
        output.write(f"pdf_attachment_url={attachment_url}\n")
    print("Accepted one HTTPS recruitment URL and checked for an optional GitHub PDF attachment.")


if __name__ == "__main__":
    main()
