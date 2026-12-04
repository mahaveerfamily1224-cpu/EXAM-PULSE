import unittest
from unittest.mock import Mock
from scripts.source_monitor import check_source, host_allowed

class SourceMonitorTests(unittest.TestCase):
    def setUp(self):
        self.source = {"id":"tnpsc","name":"TNPSC","url":"https://www.tnpsc.gov.in/",
                       "domain_allowlist":["tnpsc.gov.in"]}

    def test_domain_allowlist_accepts_official_host_and_subdomain(self):
        self.assertTrue(host_allowed("https://www.tnpsc.gov.in/", ["tnpsc.gov.in"]))
        self.assertFalse(host_allowed("https://tnpsc.gov.in.example.com/", ["tnpsc.gov.in"]))

    def test_blocks_unapproved_configured_url_without_network(self):
        source = {**self.source, "url":"https://example.com"}
        result = check_source(source)
        self.assertEqual(result["status"], "blocked")

    def test_records_reachability_without_claiming_vacancy_verification(self):
        response = Mock()
        response.__enter__ = Mock(return_value=response)
        response.__exit__ = Mock(return_value=False)
        response.geturl.return_value = "https://www.tnpsc.gov.in/"
        response.status = 200
        response.read.return_value = b"official portal"
        opener = Mock(return_value=response)
        result = check_source(self.source, opener=opener)
        self.assertEqual(result["status"], "ok")
        self.assertIn("manual official-notification review", result["note"])
        self.assertNotIn("verified", result)

if __name__ == "__main__":
    unittest.main()
