import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("seed_official_review_leads", ROOT / "scripts/seed_official_review_leads.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
merge_seed_leads = module.merge_seed_leads


class OfficialSourceSeedTests(unittest.TestCase):
    def test_seed_leads_are_added_to_automatic_discovery_queue(self):
        queue, added, refreshed = merge_seed_leads({"leads": []}, [
            {"id": "a", "status": "detected", "title": "Official notice"}
        ])
        self.assertEqual(added, 1)
        self.assertEqual(refreshed, 0)
        self.assertEqual(queue["leads"][0]["status"], "detected")

    def test_seed_merge_is_idempotent(self):
        seed = {"id": "a", "status": "needs_review", "title": "Official notice"}
        queue, added, _ = merge_seed_leads({"leads": []}, [seed])
        queue, added_again, refreshed = merge_seed_leads(queue, [seed])
        self.assertEqual(added, 1)
        self.assertEqual(added_again, 0)
        self.assertEqual(refreshed, 1)
        self.assertEqual(len(queue["leads"]), 1)

    def test_seed_never_overwrites_terminal_decision(self):
        prior = {"id": "a", "status": "rejected", "reviewer_notes": "Expired notice"}
        queue, added, refreshed = merge_seed_leads({"leads": [prior]}, [
            {"id": "a", "status": "needs_review", "title": "Official notice"}
        ])
        self.assertEqual(added, 0)
        self.assertEqual(refreshed, 0)
        self.assertEqual(queue["leads"][0]["status"], "rejected")
        self.assertEqual(queue["leads"][0]["reviewer_notes"], "Expired notice")


if __name__ == "__main__":
    unittest.main()
