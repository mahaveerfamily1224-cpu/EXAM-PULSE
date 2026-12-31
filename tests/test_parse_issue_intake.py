import unittest
from scripts.parse_issue_intake import parse_issue, parse_issue_details


def payload(title="[AI Intake] recruitment.example.gov.in", body=None):
    return {"issue": {"title": title, "body": body or (
        "### Official job URL\n\nhttps://recruitment.example.gov.in/notice\n\n"
        "### Source ID (optional)\n\ntnpsc\n"
    )}}


class ParseIssueIntakeTests(unittest.TestCase):
    def test_parses_official_url_and_source_id(self):
        self.assertEqual(parse_issue(payload()), ("https://recruitment.example.gov.in/notice", "tnpsc"))

    def test_parses_github_issue_pdf_attachment(self):
        body = (
            "### Official job URL\n\nhttps://www.tnpsc.gov.in/notice\n\n"
            "### Source ID (optional)\n\ntnpsc\n\n"
            "[Official notification](https://github.com/user-attachments/files/123456/notice.pdf)"
        )
        self.assertEqual(
            parse_issue_details(payload(body=body)),
            ("https://www.tnpsc.gov.in/notice", "tnpsc",
             "https://github.com/user-attachments/files/123456/notice.pdf")
        )

    def test_blank_source_id_does_not_consume_pdf_attachment(self):
        body = (
            "### Official job URL\n"
            "https://careers.bhel.in/et_st_2027/ET%20Detailed%20AD%202026.pdf\n\n"
            "### Source ID (optional)\n\n"
            "[ET Detailed AD 2026.pdf](https://github.com/user-attachments/files/37041519/ET.Detailed.AD.2026.pdf)"
        )
        self.assertEqual(
            parse_issue_details(payload(
                title="[AI Intake] BHEL notification PDF end-to-end test",
                body=body,
            )),
            (
                "https://careers.bhel.in/et_st_2027/ET%20Detailed%20AD%202026.pdf",
                "",
                "https://github.com/user-attachments/files/37041519/ET.Detailed.AD.2026.pdf",
            ),
        )

    def test_attachment_from_untrusted_host_is_not_extracted(self):
        body = (
            "### Official job URL\n\nhttps://www.tnpsc.gov.in/notice\n\n"
            "### Source ID (optional)\n\ntnpsc\n\n"
            "[PDF](https://example.com/notice.pdf)"
        )
        self.assertEqual(parse_issue_details(payload(body=body))[2], "")

    def test_rejects_non_intake_issue(self):
        with self.assertRaises(ValueError):
            parse_issue(payload(title="General question"))

    def test_rejects_http_url(self):
        body = "### Official job URL\n\nhttp://example.gov.in/job\n"
        with self.assertRaises(ValueError):
            parse_issue(payload(body=body))

    def test_rejects_missing_url(self):
        with self.assertRaises(ValueError):
            parse_issue(payload(body="No URL submitted"))

    def test_rejects_credentials_in_url(self):
        body = "### Official job URL\n\nhttps://user:pass@example.gov.in/job\n"
        with self.assertRaises(ValueError):
            parse_issue(payload(body=body))


if __name__ == "__main__":
    unittest.main()
