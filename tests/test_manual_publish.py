import importlib.util
import unittest
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("manual_publish", ROOT / "scripts/publish_manual_job.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

class ManualPublishTests(unittest.TestCase):
    def setUp(self):
        self.sources = [{
            "id": "tnpsc", "name": "TNPSC", "category": "tamil-nadu",
            "source_type": "official_portal", "enabled": True,
            "domain_allowlist": ["tnpsc.gov.in", "tnpscexams.in"]
        }]
        self.inputs = {
            "organization": "Tamil Nadu Public Service Commission",
            "post_title": "Junior Assistant Recruitment",
            "source_id": "tnpsc",
            "notification_number": "01/2027",
            "region": "TN",
            "application_start": "2026-12-28",
            "application_end": "2027-01-20",
            "vacancies": "120",
            "qualification_summary": "12th pass",
            "official_notification_url": "https://www.tnpsc.gov.in/notification.pdf",
            "application_url": "https://tnpscexams.in/apply",
            "confirmed_official_notice": "true",
            "confirmed_application_url": "true"
        }

    def test_creates_manual_record_and_uses_registry_category(self):
        job = m.build_manual_job(self.inputs, self.sources, [], today=date(2026, 12, 29),
                                 now=datetime.fromisoformat("2026-12-29T10:00:00+05:30"), actor="admin")
        self.assertEqual(job["category"], "tamil-nadu")
        self.assertEqual(job["publication_mode"], "manual")
        self.assertEqual(job["vacancies"], 120)
        self.assertEqual(job["status"], "detected")

    def test_rejects_unconfirmed_official_checks(self):
        values = {**self.inputs, "confirmed_application_url": "false"}
        with self.assertRaisesRegex(ValueError, "Confirm"):
            m.build_manual_job(values, self.sources, [], today=date(2026, 12, 29))

    def test_rejects_notification_from_unrelated_domain(self):
        values = {**self.inputs, "official_notification_url": "https://fake.example/notice.pdf"}
        with self.assertRaisesRegex(ValueError, "official source domain"):
            m.build_manual_job(values, self.sources, [], today=date(2026, 12, 29))

    def test_rejects_pdf_as_apply_destination(self):
        values = {**self.inputs, "application_url": "https://www.tnpsc.gov.in/notification.pdf"}
        with self.assertRaisesRegex(ValueError, "not an application destination"):
            m.build_manual_job(values, self.sources, [], today=date(2026, 12, 29))

    def test_rejects_duplicate_notification(self):
        existing = [{"id": "old", "official_notification_url": self.inputs["official_notification_url"]}]
        with self.assertRaisesRegex(ValueError, "already exists"):
            m.build_manual_job(self.inputs, self.sources, existing, today=date(2026, 12, 29))

    def test_unknown_vacancies_can_be_left_blank(self):
        values = {**self.inputs, "vacancies": ""}
        job = m.build_manual_job(values, self.sources, [], today=date(2026, 12, 29))
        self.assertNotIn("vacancies", job)

if __name__ == "__main__":
    unittest.main()
