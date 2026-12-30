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

    def test_classifies_ssl_and_redirect_errors_without_disguising_failures(self):
        import urllib.error
        for message, expected in [
            ("certificate has expired", "ssl_cert_expired"),
            ("Hostname mismatch, certificate is not valid", "ssl_hostname_mismatch"),
            ("unable to get local issuer certificate", "ssl_missing_chain"),
        ]:
            opener = Mock(side_effect=urllib.error.URLError(message))
            result = check_source(self.source, opener=opener)
            self.assertEqual(result["status"], "error")
            self.assertEqual(result["error_kind"], expected)
            self.assertEqual(opener.call_count, 1)

    def test_redirect_outside_allowlist_records_final_url(self):
        response = Mock()
        response.__enter__ = Mock(return_value=response)
        response.__exit__ = Mock(return_value=False)
        response.geturl.return_value = "https://migrated.gov.in/"
        response.status = 200
        opener = Mock(return_value=response)
        result = check_source(self.source, opener=opener)
        self.assertEqual(result["status"], "blocked")
        self.assertEqual(result["error_kind"], "redirect_outside_allowlist")
        self.assertEqual(result["final_url"], "https://migrated.gov.in/")

    def test_summary_counts_by_error_kind(self):
        from scripts.source_monitor import build_summary
        summary = build_summary([
            {"status": "ok", "error_kind": "ok"},
            {"status": "error", "error_kind": "timeout"},
            {"status": "error", "error_kind": "ssl_missing_chain"},
            {"status": "blocked", "error_kind": "redirect_outside_allowlist"},
        ])
        self.assertEqual(summary["total"], 4)
        self.assertEqual(summary["ok"], 1)
        self.assertEqual(summary["error"], 2)
        self.assertEqual(summary["blocked"], 1)
        self.assertEqual(summary["by_error_kind"]["timeout"], 1)


if __name__ == "__main__":
    unittest.main()
