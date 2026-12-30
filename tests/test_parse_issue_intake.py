import unittest
from scripts.parse_issue_intake import parse_issue


def payload(title="[AI Intake] recruitment.example.gov.in", body=None):
    return {"issue": {"title": title, "body": body or (
        "### Official job URL\n\nhttps://recruitment.example.gov.in/notice\n\n"
        "### Source ID (optional)\n\ntnpsc\n"
    )}}


class ParseIssueIntakeTests(unittest.TestCase):
    def test_parses_official_url_and_source_id(self):
        self.assertEqual(parse_issue(payload()), ("https://recruitment.example.gov.in/notice", "tnpsc"))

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

    def test_handles_crlf_angle_brackets_and_no_response_placeholder(self):
        body = (
            "### Official job URL\r\n\r\n<https://recruitment.example.gov.in/notice.pdf>\r\n\r\n"
            "### Source ID (optional)\r\n\r\n_No response_\r\n"
        )
        self.assertEqual(parse_issue(payload(body=body)), ("https://recruitment.example.gov.in/notice.pdf", ""))


if __name__ == "__main__":
    unittest.main()
