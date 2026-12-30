import unittest
from scripts.compact_discovery_queue import compact_leads


class CompactDiscoveryQueueTests(unittest.TestCase):
    def test_drops_nav_noise_and_stale_pre_2024_leads_without_deadlines(self):
        leads = [
            {"id": "1", "source_id": "tnpsc", "title": "Archive", "status": "detected", "detected_official_links": []},
            {"id": "2", "source_id": "sebi", "title": "10-Oct-2017 SEBI Call Letter", "status": "official_link_reachable", "detected_official_links": []},
            {"id": "3", "source_id": "upsc", "title": "Combined Defence Services Examination 2026", "status": "official_link_reachable",
             "detected_official_links": [{"url": "https://upsc.gov.in/cds.pdf", "source_id": "upsc"}]},
        ]
        out, stats = compact_leads(leads)
        self.assertEqual([x["id"] for x in out], ["3"])
        self.assertEqual(stats["dropped_noise"], 2)

    def test_deduplicates_links_checks_and_cleans_script_noise(self):
        leads = [
            {
                "id": "a", "source_id": "ibps",
                "title": "Recruitment of Clerk function mypopup(url,w,h) { window.open(url); }",
                "status": "needs_review",
                "detected_official_links": [
                    {"url": "https://ibps.in/notice.pdf#top", "source_id": "ibps"},
                    {"url": "https://ibps.in/notice.pdf", "source_id": "ibps"},
                ],
                "official_link_checks": [
                    {"source_id": "ibps", "url": "https://ibps.in/notice.pdf", "checked_at": "2026-12-01T00:00:00Z", "reachable": False, "http_status": 500},
                    {"source_id": "ibps", "url": "https://ibps.in/notice.pdf", "checked_at": "2026-12-02T00:00:00Z", "reachable": True, "http_status": 200},
                ],
            },
            {
                "id": "b", "source_id": "ibps",
                "title": "Recruitment of Clerk 2026",
                "status": "official_link_reachable",
                "observed_application_end": "2027-01-15",
                "detected_official_links": [{"url": "https://ibps.in/notice.pdf", "source_id": "ibps"}],
            },
        ]
        out, stats = compact_leads(leads)
        self.assertEqual(len(out), 1)
        self.assertEqual(out[0]["id"], "b")
        self.assertEqual(stats["deduped"], 1)


if __name__ == "__main__":
    unittest.main()
