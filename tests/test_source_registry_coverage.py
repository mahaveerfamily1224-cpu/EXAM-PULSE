import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class SourceRegistryCoverageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        config = json.loads((ROOT / "sources/sources.json").read_text(encoding="utf-8"))
        cls.sources = {item["id"]: item for item in config["sources"]}

    def test_screenshot_gap_institutions_have_official_recruitment_sources(self):
        expected = {
            "nlc-india", "iit-madras-staff", "iit-madras-icsr",
            "cutn-careers", "cdfd-recruitment", "csir-igib-permanent",
            "csir-nml-permanent", "csir-nml-project",
        }
        self.assertTrue(expected.issubset(self.sources))

    def test_district_recruitment_pages_are_individually_monitored(self):
        expected = {
            "mayiladuthurai-district-recruitment",
            "ranipet-district-recruitment",
            "nilgiris-district-recruitment",
            "salem-district-recruitment",
        }
        self.assertTrue(expected.issubset(self.sources))

    def test_every_added_source_is_enabled_and_domain_scoped(self):
        for source_id in (
            "nlc-india", "iit-madras-staff", "iit-madras-icsr",
            "cutn-careers", "cdfd-recruitment", "csir-igib-permanent",
            "csir-nml-permanent", "csir-nml-project",
            "mayiladuthurai-district-recruitment",
            "ranipet-district-recruitment",
            "nilgiris-district-recruitment",
            "salem-district-recruitment",
        ):
            with self.subTest(source_id=source_id):
                source = self.sources[source_id]
                self.assertTrue(source["enabled"])
                self.assertEqual(source["source_type"], "official_portal")
                self.assertTrue(source["domain_allowlist"])
                self.assertEqual(source["verification_mode"], "manual_review_required")


if __name__ == "__main__":
    unittest.main()
