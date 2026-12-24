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


class PublisherExpiryTests(unittest.TestCase):
    def test_past_deadline_is_expired(self):
        jobs = [{"id": "old", "status": "detected", "application_end": "2026-12-05"}]
        published, expired, skipped = publisher.split_current_jobs(jobs, today=date(2026, 12, 7))
        self.assertEqual(published, [])
        self.assertEqual(expired, ["old"])
        self.assertEqual(skipped, [])
        self.assertEqual(jobs[0]["status"], "expired")

    def test_deadline_today_is_auto_published_without_review_metadata(self):
        jobs = [{"id": "today", "status": "needs_review", "application_end": "2026-12-07"}]
        published, expired, skipped = publisher.split_current_jobs(jobs, today=date(2026, 12, 7))
        self.assertEqual(len(published), 1)
        self.assertEqual(published[0]["status"], "auto_published")
        self.assertEqual(published[0]["publication_mode"], "automatic")
        self.assertEqual(expired, [])
        self.assertEqual(skipped, [])

    def test_future_deadline_is_auto_published(self):
        jobs = [{"id": "future", "status": "detected", "application_end": "2026-12-18"}]
        published, expired, skipped = publisher.split_current_jobs(jobs, today=date(2026, 12, 7))
        self.assertEqual(len(published), 1)
        self.assertEqual(expired, [])
        self.assertEqual(skipped, [])

    def test_missing_or_invalid_deadline_is_not_assumed_open(self):
        for value in (None, "", "not-a-date"):
            with self.subTest(value=value):
                published, expired, skipped = publisher.split_current_jobs(
                    [{"id": "unknown", "status": "detected", "application_end": value}],
                    today=date(2026, 12, 7),
                )
                self.assertEqual(published, [])
                self.assertEqual(expired, [])
                self.assertEqual(skipped, ["unknown"])


if __name__ == "__main__":
    unittest.main()
