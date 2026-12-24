import importlib.util
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
spec = importlib.util.spec_from_file_location("import_tamilanguide_jobs", ROOT / "scripts/import_tamilanguide_jobs.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class TamilanguideImportTests(unittest.TestCase):
    def test_article_becomes_structured_vacancy_with_source_and_links(self):
        lead = {
            "id": "tg-tnrd-chengalpattu",
            "title": "TNRD Chengalpattu Recruitment 2026 73 Panchayat Secretary Posts",
            "discovery_source": "tamilanguide",
            "discovery_url": "https://tamilanguide.in/tnrd-chengalpattu-recruitment-2026/",
            "extracted_text": (
                "Organization Name: Rural Development & Panchayat Raj Department, Government of Chengalpattu "
                "Job Category: Chengalpattu Govt Jobs Employment Type: Regular Basis "
                "Total No of Vacancies: 73 Panchayat Secretary Posts Place of Posting: Chengalpattu "
                "Application Start Date: 12.12.2026 Application Last Date: 26.12.2026 "
                "Educational Qualification: 10th (SSLC)"
            ),
            "vacancies_hint": 73,
            "qualification_hint": "10th (SSLC)",
            "detected_external_links": [
                "https://cdn.s3waas.gov.in/s3/notification.pdf",
                "https://tnrd.tn.gov.in/apply"
            ],
            "detected_link_labels": [
                {"label": "Official Notification PDF Download Link", "url": "https://cdn.s3waas.gov.in/s3/notification.pdf"},
                {"label": "Online Application Form Link", "url": "https://tnrd.tn.gov.in/apply"}
            ],
            "last_seen_at": "2026-12-24T12:00:00+05:30"
        }
        job = module.article_to_job(lead)
        self.assertEqual(job["source_id"], "recruitment-discovery")
        self.assertEqual(job["discovery_source"], "external_recruitment_discovery")
        self.assertIsNone(job["discovery_url"])
        self.assertEqual(job["application_end"], "2026-12-26")
        self.assertEqual(job["vacancies"], 73)
        self.assertEqual(job["official_notification_url"], "https://cdn.s3waas.gov.in/s3/notification.pdf")
        self.assertEqual(job["application_url"], "https://tnrd.tn.gov.in/apply")
        self.assertEqual(job["status"], "detected")

    def test_missing_deadline_or_external_link_is_not_imported(self):
        base = {
            "title": "Sample Recruitment",
            "extracted_text": "Organization Name: Sample Department",
            "detected_external_links": [],
            "detected_link_labels": []
        }
        self.assertIsNone(module.article_to_job(base))

    def test_third_party_apply_link_is_rejected(self):
        lead = {
            "id": "tg-third-party",
            "title": "Sample Recruitment 2026",
            "extracted_text": "Organization Name: Sample Department Application Last Date: 31.12.2026",
            "detected_external_links": ["https://apply.example.com/form"],
            "detected_link_labels": [{"label": "Apply Online", "url": "https://apply.example.com/form"}]
        }
        self.assertIsNone(module.article_to_job(lead))

    def test_terminal_job_is_not_overwritten(self):
        existing = [{"id": "tg-tg-sample", "status": "expired", "post_title": "Old"}]
        lead = {
            "id": "tg-sample", "title": "Sample Recruitment",
            "discovery_source": "tamilanguide", "extracted_text": "Application Last Date: 31.12.2026",
            "detected_external_links": ["https://example.gov.in/notice.pdf"],
            "detected_link_labels": []
        }
        jobs, imported, skipped = module.merge_jobs(existing, [lead])
        self.assertEqual(jobs[0]["status"], "expired")
        self.assertEqual(imported, 0)


if __name__ == "__main__":
    unittest.main()
