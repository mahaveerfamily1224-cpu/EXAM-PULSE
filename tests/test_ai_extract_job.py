import importlib.util
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("ai_extract_job", ROOT / "scripts/ai_extract_job.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class AiExtractJobTests(unittest.TestCase):
    def setUp(self):
        self.sources = [{
            "id": "tnpsc", "name": "TNPSC", "enabled": True,
            "source_type": "official_portal",
            "domain_allowlist": ["tnpsc.gov.in", "tnpscexams.in"]
        }]

    def test_identifies_source_from_official_domain(self):
        with patch.object(module, "safe_public_url", return_value=True):
            source = module.identify_source("https://www.tnpsc.gov.in/notifications", self.sources)
        self.assertEqual(source["id"], "tnpsc")

    def test_rejects_unregistered_domain(self):
        with patch.object(module, "safe_public_url", return_value=True):
            with self.assertRaisesRegex(ValueError, "does not match"):
                module.identify_source("https://fake-tnpsc.gov.in/notice", self.sources)

    def test_rejects_wrong_explicit_source(self):
        with patch.object(module, "safe_public_url", return_value=True):
            with self.assertRaisesRegex(ValueError, "does not match"):
                module.identify_source("https://upsc.gov.in/notice", self.sources, "tnpsc")

    def test_rejects_http_and_local_addresses(self):
        self.assertFalse(module.safe_public_url("http://www.tnpsc.gov.in/"))
        self.assertFalse(module.safe_public_url("https://127.0.0.1/"))
        self.assertFalse(module.safe_public_url("https://localhost/"))

    def test_host_allowlist_uses_domain_boundary(self):
        self.assertTrue(module.host_matches("jobs.tnpsc.gov.in", ["tnpsc.gov.in"]))
        self.assertFalse(module.host_matches("tnpsc.gov.in.fake.example", ["tnpsc.gov.in"]))

    def test_shared_domains_require_source_id(self):
        shared = self.sources + [{
            "id": "tnpsc-press-releases", "name": "TNPSC Press Releases", "enabled": True,
            "source_type": "official_portal", "domain_allowlist": ["tnpsc.gov.in"]
        }]
        with patch.object(module, "safe_public_url", return_value=True):
            with self.assertRaisesRegex(ValueError, "Supply source_id"):
                module.identify_source("https://www.tnpsc.gov.in/English/Notification1.aspx", shared)
            source = module.identify_source(
                "https://www.tnpsc.gov.in/English/Notification1.aspx", shared, "tnpsc")
        self.assertEqual(source["id"], "tnpsc")


if __name__ == "__main__":
    unittest.main()
