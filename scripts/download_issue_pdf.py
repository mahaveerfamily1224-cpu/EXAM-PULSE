"""Safely download a GitHub issue PDF attachment for one ephemeral intake run."""
import argparse
import ipaddress
import socket
from pathlib import Path
from urllib.parse import urljoin, urlparse
from urllib.request import HTTPRedirectHandler, Request, build_opener

MAX_BYTES = 12 * 1024 * 1024
# GitHub redirects issue-file attachments to its own object host and signed,
# fixed GitHub-owned S3 buckets. Do not allow arbitrary S3 hosts.
ALLOWED_HOSTS = {
    "github.com",
    "private-user-images.githubusercontent.com",
    "objects.githubusercontent.com",
    "github-production-user-asset-6210df.s3.amazonaws.com",
    "github-production-repository-file-5c1aeb.s3.amazonaws.com",
}
ROOT = Path(__file__).resolve().parents[1]


def validate_url(url):
    parsed = urlparse(url)
    if parsed.scheme != "https" or parsed.hostname not in ALLOWED_HOSTS:
        raise ValueError("Attachment URL or redirect host is not allowed.")
    if parsed.username or parsed.password:
        raise ValueError("Attachment URL must not contain credentials.")
    if parsed.hostname == "github.com" and not parsed.path.startswith("/user-attachments/"):
        raise ValueError("Only GitHub user-attachment URLs are accepted.")
    try:
        addresses = socket.getaddrinfo(parsed.hostname, 443, type=socket.SOCK_STREAM)
        if not addresses or any(not ipaddress.ip_address(item[4][0]).is_global for item in addresses):
            raise ValueError("Attachment host did not resolve exclusively to public addresses.")
    except socket.gaierror as exc:
        raise ValueError("Could not resolve the GitHub attachment host.") from exc


class SafeRedirectHandler(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        target = urljoin(req.full_url, newurl)
        validate_url(target)
        return super().redirect_request(req, fp, code, msg, headers, target)


def download(url, output_path):
    validate_url(url)
    destination = (ROOT / output_path).resolve()
    if not destination.is_relative_to(ROOT):
        raise ValueError("Output path must remain inside the repository workspace.")
    request = Request(url, headers={"User-Agent": "EXAM-PULSE-Intake/1.0", "Accept": "application/pdf"})
    opener = build_opener(SafeRedirectHandler())
    with opener.open(request, timeout=45) as response:
        validate_url(response.geturl())
        raw = response.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError("PDF attachment exceeds the 12 MB safety limit.")
    if not raw.startswith(b"%PDF"):
        raise ValueError("The attached file is not a PDF. Upload the official notification PDF.")
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(raw)
    print(f"Downloaded and validated an official-notice PDF attachment ({len(raw)} bytes).")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    download(args.url, args.out)


if __name__ == "__main__":
    main()
