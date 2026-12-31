import unittest
from unittest.mock import patch

from scripts.download_issue_pdf import validate_url


class DownloadIssuePdfTests(unittest.TestCase):
    def test_rejects_non_github_attachment_host(self):
        with self.assertRaisesRegex(ValueError, "not allowed"):
            validate_url("https://example.com/notice.pdf")

    def test_rejects_http_attachment_url(self):
        with self.assertRaisesRegex(ValueError, "not allowed"):
            validate_url("http://github.com/user-attachments/files/1/notice.pdf")

    def test_rejects_non_attachment_github_path(self):
        with self.assertRaisesRegex(ValueError, "user-attachment"):
            validate_url("https://github.com/owner/repo/notice.pdf")

    def test_accepts_public_github_attachment_url(self):
        with patch("scripts.download_issue_pdf.socket.getaddrinfo",
                   return_value=[(None, None, None, None, ("140.82.112.3", 443))]):
            validate_url("https://github.com/user-attachments/files/123/notice.pdf")


if __name__ == "__main__":
    unittest.main()
