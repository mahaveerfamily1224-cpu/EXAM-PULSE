import importlib.util
import sys
import unittest
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
spec = importlib.util.spec_from_file_location("publisher", ROOT / "scripts/publisher.py")
publisher = importlib.util.module_from_spec(spec)
spec.loader.exec_module(publisher)
split_current_jobs = publisher.split_current_jobs


class PublisherExpiryTests(unittest.TestCase):
    def test_past_deadline_verified_job_is_expired_and_not_published(self):
        jobs = [{"id": "old", "status": "verified", "application_end": "2026-12-05"}]
        published, expired = split_current_jobs(jobs, today=date(2026, 12, 7))
        self.assertEqual(published, [])
        self.assertEqual(expired, ["old"])
        self.assertEqual(jobs[0]["status"], "expired")

    def test_deadline_today_remains_active(self):
        jobs = [{"id": "today", "status": "verified", "application_end": "2026-12-07"}]
        published, expired = split_current_jobs(jobs, today=date(2026, 12, 7))
        self.assertEqual(len(published), 1)
        self.assertEqual(published[0]["status"], "published")
        self.assertEqual(expired, [])

    def test_future_deadline_remains_active(self):
        jobs = [{"id": "future", "status": "verified", "application_end": "2026-12-18"}]
        published, expired = split_current_jobs(jobs, today=date(2026, 12, 7))
        self.assertEqual(len(published), 1)
        self.assertEqual(expired, [])

    def test_verified_job_without_valid_deadline_fails_closed(self):
        for value in (None, "", "not-a-date"):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    split_current_jobs([{"id": "bad", "status": "verified", "application_end": value}], today=date(2026, 12, 7))


if __name__ == "__main__":
    unittest.main()
