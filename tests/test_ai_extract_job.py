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
            source, verified = module.identify_source("https://www.tnpsc.gov.in/notifications", self.sources)
        self.assertTrue(verified)
        self.assertEqual(source["id"], "tnpsc")

    def test_unregistered_domain_becomes_pending_candidate(self):
        with patch.object(module, "safe_public_url", return_value=True):
            candidate, verified = module.identify_source(
                "https://new-recruitment.example/notice", self.sources)
        self.assertFalse(verified)
        self.assertEqual(candidate["source_type"], "unverified_candidate")
        self.assertEqual(candidate["verification_status"], "pending")
        self.assertEqual(candidate["domain_allowlist"], ["new-recruitment.example"])

    def test_existing_pending_domain_can_be_reused_but_not_trusted(self):
        pending = [{
            "id": "pending-careers-example-org", "name": "careers.example.org",
            "source_type": "unverified_candidate", "domain_allowlist": ["careers.example.org"]
        }]
        with patch.object(module, "safe_public_url", return_value=True):
            candidate, verified = module.identify_source(
                "https://careers.example.org/jobs", self.sources, pending_sources=pending)
        self.assertFalse(verified)
        self.assertEqual(candidate["id"], "pending-careers-example-org")

    def test_pending_registry_records_new_urls_without_trusting_them(self):
        pending = {"schema_version": "1.0.0", "sources": []}
        candidate = {
            "id": "pending-careers-example-org", "domain_allowlist": ["careers.example.org"],
            "submitted_urls": ["https://careers.example.org/notice"], "submission_count": 1,
            "verification_status": "pending", "source_type": "unverified_candidate"
        }
        module.update_pending_registry(candidate, pending, "https://careers.example.org/notice")
        module.update_pending_registry(candidate, pending, "https://careers.example.org/notice-2")
        self.assertEqual(len(pending["sources"]), 1)
        self.assertEqual(pending["sources"][0]["submission_count"], 2)
        self.assertEqual(pending["sources"][0]["verification_status"], "pending")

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
            source, verified = module.identify_source(
                "https://www.tnpsc.gov.in/English/Notification1.aspx", shared, "tnpsc")
        self.assertTrue(verified)
        self.assertEqual(source["id"], "tnpsc")

    def test_source_id_is_case_insensitive(self):
        with patch.object(module, "safe_public_url", return_value=True):
            source, verified = module.identify_source(
                "https://www.tnpsc.gov.in/notifications", self.sources, "TNPSC")
        self.assertTrue(verified)
        self.assertEqual(source["id"], "tnpsc")

    def test_pending_registry_rejects_invalid_json_with_clear_error(self):
        import tempfile
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "pending-sources.json"
            path.write_text('{"sources": []}\\n', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Invalid JSON in"):
                module.load_pending_registry(path)

    def test_pending_registry_loads_valid_json(self):
        import tempfile, json
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "pending-sources.json"
            path.write_text(json.dumps({"schema_version": "1.0.0", "sources": []}), encoding="utf-8")
            self.assertEqual(module.load_pending_registry(path)["sources"], [])

    def test_local_pdf_is_read_without_network_fetch(self):
        import tempfile
        with tempfile.TemporaryDirectory(dir=module.ROOT) as directory:
            root = Path(directory)
            (root / "notice.pdf").write_bytes(b"%PDF-test-content")
            relative = (root / "notice.pdf").relative_to(module.ROOT)
            with patch.object(module, "pdf_text", return_value="Official vacancy notification text"):
                documents, material = module.extract_local_pdf(str(relative), "https://careers.bhel.in/et_st_2027/ET%20Detailed%20AD%202026.pdf")
            self.assertEqual(documents[0]["kind"], "pdf")
            self.assertIn("Official vacancy notification text", material)
            self.assertTrue(documents[0]["sha256"])

    def test_local_pdf_rejects_path_outside_repository(self):
        with self.assertRaisesRegex(ValueError, "inside the checked-out repository"):
            module.extract_local_pdf("../outside.pdf", "https://careers.bhel.in/notice.pdf")

if __name__ == "__main__":
    unittest.main()
