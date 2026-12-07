import importlib.util
import sys
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("verify_discoveries", ROOT / "scripts/verify_discoveries.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class OfficialLinkCacheTests(unittest.TestCase):
    def test_recent_official_link_check_is_reused(self):
        now = datetime(2026, 12, 7, 8, 0, tzinfo=timezone.utc)
        lead = {
            "id": "a", "status": "needs_review",
            "detected_official_links": [{"source_id": "upsc", "url": "https://upsc.gov.in/notice.pdf"}],
            "official_link_checks": [{
                "source_id": "upsc", "url": "https://upsc.gov.in/notice.pdf",
                "checked_at": (now - timedelta(hours=2)).isoformat(), "reachable": True
            }]
        }
        lead_items, pending, cached = module.collect_link_checks([lead], now)
        self.assertEqual(pending, {})
        self.assertEqual(len(cached), 1)
        self.assertEqual(lead_items["a"], [("upsc", "https://upsc.gov.in/notice.pdf")])

    def test_stale_check_is_requeued(self):
        now = datetime(2026, 12, 7, 8, 0, tzinfo=timezone.utc)
        lead = {
            "id": "a", "status": "needs_review",
            "detected_official_links": [{"source_id": "upsc", "url": "https://upsc.gov.in/notice.pdf"}],
            "official_link_checks": [{
                "source_id": "upsc", "url": "https://upsc.gov.in/notice.pdf",
                "checked_at": (now - timedelta(days=2)).isoformat(), "reachable": True
            }]
        }
        _, pending, cached = module.collect_link_checks([lead], now)
        self.assertEqual(len(pending), 1)
        self.assertEqual(cached, {})

    def test_duplicate_url_across_leads_is_checked_once(self):
        now = datetime(2026, 12, 7, 8, 0, tzinfo=timezone.utc)
        url = "https://upsc.gov.in/notice.pdf"
        leads = [
            {"id": "a", "status": "needs_review", "detected_official_links": [{"source_id": "upsc", "url": url}]},
            {"id": "b", "status": "needs_review", "detected_official_links": [{"source_id": "upsc", "url": url}]}
        ]
        lead_items, pending, cached = module.collect_link_checks(leads, now)
        self.assertEqual(len(pending), 1)
        self.assertEqual(len(lead_items), 2)
        self.assertEqual(cached, {})


if __name__ == "__main__":
    unittest.main()
