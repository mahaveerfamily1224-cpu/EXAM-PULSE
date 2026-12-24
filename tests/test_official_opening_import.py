import sys
import unittest
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from import_official_openings import parse_openings


class OfficialOpeningImportTests(unittest.TestCase):
    def setUp(self):
        self.source = {"domain_allowlist": ["ibps.in"]}

    def test_imports_public_openings_with_dates(self):
        html = """
        <table><tr><th>Organization</th><th>Details</th><th>Starts From</th><th>Ends On</th></tr>
        <tr><td><a href="https://ibpsreg.ibps.in/sidbimay26/">SIDBI Recruitment of Officers</a></td><td>SIDBI</td><td>21-Nov-2026</td><td>11-Dec-2026</td></tr>
        </table>
        """
        jobs = parse_openings(html, self.source, today=date(2026, 12, 4))
        self.assertEqual(len(jobs), 1)
        self.assertEqual(jobs[0]["application_end"], "2026-12-11")
        self.assertEqual(jobs[0]["status"], "auto_published")
        self.assertIsNone(jobs[0]["vacancies"])

    def test_excludes_internal_promotion_and_expired_rows(self):
        html = """
        <table>
        <tr><td><a href="https://ibpsreg.ibps.in/bmc/">BMC Promotion for Senior Inspector</a></td><td>26-Nov-2026</td><td>16-Dec-2026</td></tr>
        <tr><td><a href="https://ibpsreg.ibps.in/old/">Old recruitment</a></td><td>01-Oct-2026</td><td>31-Oct-2026</td></tr>
        </table>
        """
        self.assertEqual(parse_openings(html, self.source, today=date(2026, 12, 4)), [])

    def test_rejects_non_allowlisted_application_links(self):
        html = """
        <table><tr><td><a href="https://example.com/apply">Public recruitment</a></td><td>01-Dec-2026</td><td>15-Dec-2026</td></tr></table>
        """
        self.assertEqual(parse_openings(html, self.source, today=date(2026, 12, 4)), [])


if __name__ == "__main__":
    unittest.main()
