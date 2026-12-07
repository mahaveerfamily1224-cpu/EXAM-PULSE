import unittest

from seed_official_review_leads import merge_seed_leads


class ManualReviewSeedTests(unittest.TestCase):
    def test_seed_leads_are_added_only_to_review_queue(self):
        queue, added, refreshed = merge_seed_leads({"leads": []}, [
            {"id": "a", "status": "needs_review", "title": "Official notice"}
        ])
        self.assertEqual(added, 1)
        self.assertEqual(refreshed, 0)
        self.assertEqual(queue["leads"][0]["status"], "needs_review")

    def test_seed_merge_is_idempotent(self):
        seed = {"id": "a", "status": "needs_review", "title": "Official notice"}
        queue, added, _ = merge_seed_leads({"leads": []}, [seed])
        queue, added_again, refreshed = merge_seed_leads(queue, [seed])
        self.assertEqual(added, 1)
        self.assertEqual(added_again, 0)
        self.assertEqual(refreshed, 1)
        self.assertEqual(len(queue["leads"]), 1)

    def test_seed_never_overwrites_reviewed_decision(self):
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
