import json
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

class AppDataContractTests(unittest.TestCase):
    def read(self, path):
        return json.loads((ROOT/path).read_text(encoding="utf-8"))

    def test_app_feed_contains_only_published_records(self):
        feed=self.read("app/data/published-jobs.json")
        self.assertTrue(all(job.get("status") in {"published", "auto_published"} for job in feed.get("jobs",[])))

    def test_root_and_app_feeds_start_in_sync(self):
        self.assertEqual(self.read("data/published-jobs.json"),self.read("app/data/published-jobs.json"))

    def test_source_ids_are_unique(self):
        sources=self.read("sources/sources.json")["sources"]
        ids=[s["id"] for s in sources]
        self.assertEqual(len(ids),len(set(ids)))

    def test_category_ids_are_unique(self):
        categories=self.read("data/categories.json")["categories"]
        ids=[c["id"] for c in categories]
        self.assertEqual(len(ids),len(set(ids)))

    def test_calendar_is_valid_collection(self):
        self.assertIsInstance(self.read("app/data/exam-calendar.json").get("events"),list)

if __name__=="__main__":
    unittest.main()
