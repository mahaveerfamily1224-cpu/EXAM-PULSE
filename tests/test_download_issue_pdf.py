import unittest
from unittest.mock import patch

from scripts.download_issue_pdf import validate_url


class DownloadIssuePdfTests(unittest.TestCase):
    def assert_public_host_accepted(self, url):
        with patch("scripts.download_issue_pdf.socket.getaddrinfo",
                   return_value=[(None, None, None, None, ("140.82.112.3", 443))]):
            validate_url(url)

    def test_rejects_non_github_attachment_host(self):
        with self.assertRaisesRegex(ValueError, "not allowed"):
            validate_url("https://example.com/notice.pdf")

    def test_rejects_arbitrary_s3_host(self):
        with self.assertRaisesRegex(ValueError, "not allowed"):
            validate_url("https://attacker-bucket.s3.amazonaws.com/notice.pdf")

    def test_rejects_http_attachment_url(self):
        with self.assertRaisesRegex(ValueError, "not allowed"):
            validate_url("http://github.com/user-attachments/files/1/notice.pdf")

    def test_rejects_non_attachment_github_path(self):
        with self.assertRaisesRegex(ValueError, "user-attachment"):
            validate_url("https://github.com/owner/repo/notice.pdf")

    def test_accepts_public_github_attachment_url(self):
        self.assert_public_host_accepted("https://github.com/user-attachments/files/123/notice.pdf")

    def test_accepts_github_objects_redirect(self):
        self.assert_public_host_accepted("https://objects.githubusercontent.com/github-production-repository-file-5c1aeb/123/notice.pdf")

    def test_accepts_exact_github_s3_redirect_hosts(self):
        self.assert_public_host_accepted("https://github-production-user-asset-6210df.s3.amazonaws.com/123/notice.pdf")
        self.assert_public_host_accepted("https://github-production-repository-file-5c1aeb.s3.amazonaws.com/123/notice.pdf")


if __name__ == "__main__":
    unittest.main()
