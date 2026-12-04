import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "official_discovery", ROOT / "scripts/discover_official_portals.py"
)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

class TamilNaduNoticeDiscoveryTests(unittest.TestCase):
    def test_tnpsc_press_release_row_is_queued_from_official_domain(self):
        source = {
            "id": "tnpsc-press-releases",
            "name": "Tamil Nadu Public Service Commission — Press Releases",
            "recruitment_url": "https://tnpsc.gov.in/English/press_releases.aspx",
            "domain_allowlist": ["tnpsc.gov.in"],
        }
        html = """
        <table><tr>
          <td>132/2026</td><td>04/12/2026</td>
          <td>Press release regarding publication of notification to the post in
          Combined Technical Services Examination (Non Interview Posts)
          (Notification No.14/2026)</td>
          <td><a href="/Document/Notification_14_2026.pdf">View notification</a></td>
        </tr></table>
        """
        leads = module.extract_candidates(source, html, "2026-12-04T00:00:00+00:00")
        self.assertEqual(len(leads), 1)
        lead = leads[0]
        self.assertEqual(lead["source_id"], "tnpsc-press-releases")
        self.assertIn("Notification No.14/2026", lead["title"])
        self.assertEqual(
            lead["detected_official_links"][0]["url"],
            "https://tnpsc.gov.in/Document/Notification_14_2026.pdf",
        )
        self.assertEqual(lead["status"], "needs_review")

if __name__ == "__main__":
    unittest.main()
