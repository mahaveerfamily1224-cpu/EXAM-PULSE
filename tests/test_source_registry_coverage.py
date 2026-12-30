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

    def test_all_38_tamil_nadu_district_recruitment_pages_are_configured(self):
        expected = {
            "dnh-ddd-recruitments", "dnh-district-vacancies", "lakshadweep-recruitment", "ladakh-administration",
            "andaman-nicobar-erecruitment", "andaman-nicobar-vacancies",
            "chandigarh-recruitment", "chandigarh-public-notices-vacancies", "puducherry-recruitment",
            "dopt-vacancies",
            "tn-ariyalur-district-recruitment",
            "tn-chengalpattu-district-recruitment",
            "tn-chennai-district-recruitment",
            "tn-coimbatore-district-recruitment",
            "tn-cuddalore-district-recruitment",
            "tn-dharmapuri-district-recruitment",
            "tn-dindigul-district-recruitment",
            "tn-erode-district-recruitment",
            "tn-kallakurichi-district-recruitment",
            "tn-kancheepuram-district-recruitment",
            "tn-karur-district-recruitment",
            "tn-krishnagiri-district-recruitment",
            "tn-madurai-district-recruitment",
            "tn-nagapattinam-district-recruitment",
            "tn-kanniyakumari-district-recruitment",
            "tn-namakkal-district-recruitment",
            "tn-perambalur-district-recruitment",
            "tn-pudukkottai-district-recruitment",
            "tn-ramanathapuram-district-recruitment",
            "tn-sivaganga-district-recruitment",
            "tn-tenkasi-district-recruitment",
            "tn-thanjavur-district-recruitment",
            "tn-theni-district-recruitment",
            "tn-tiruvallur-district-recruitment",
            "tn-tiruvarur-district-recruitment",
            "tn-thoothukudi-district-recruitment",
            "tn-tiruchirappalli-district-recruitment",
            "tn-tirunelveli-district-recruitment",
            "tn-tirupathur-district-recruitment",
            "tn-tiruppur-district-recruitment",
            "tn-viluppuram-district-recruitment",
            "tn-virudhunagar-district-recruitment",
            "tn-vellore-district-recruitment",
            "mayiladuthurai-district-recruitment",
            "ranipet-district-recruitment",
            "nilgiris-district-recruitment",
            "salem-district-recruitment",
            "tn-district-jobs",
        }
        self.assertTrue(expected.issubset(self.sources))
        for source_id in expected:
            source = self.sources[source_id]
            self.assertTrue(source["enabled"])
            self.assertEqual(source["source_type"], "official_portal")
            self.assertTrue(source["domain_allowlist"])

    def test_union_territory_recruitment_sources_are_present(self):
        expected = {
            "andaman-nicobar-erecruitment", "andaman-nicobar-vacancies",
            "chandigarh-recruitment", "chandigarh-public-notices-vacancies",
            "puducherry-recruitment",
            "dnh-ddd-recruitments", "dnh-district-vacancies",
            "lakshadweep-recruitment", "ladakh-administration",
        }
        self.assertTrue(expected.issubset(self.sources))

    def test_app_source_registry_matches_backend_registry(self):
        backend = json.loads((ROOT / "sources/sources.json").read_text(encoding="utf-8"))
        app = json.loads((ROOT / "app/data/sources.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(backend["sources"]), 200, "Official source registry must not be empty or silently reduced")
        self.assertEqual(backend, app)

    def test_national_ministry_and_public_enterprise_sources_are_present(self):
        expected = {"meity-vacancies", "itpo-careers", "dopt-vacancies", "upsc-advertisements", "upsc-active-examinations", "ssc-notice-board"}
        self.assertTrue(expected.issubset(self.sources))

    def test_every_added_source_is_enabled_and_domain_scoped(self):
        for source_id in (
            "meity-vacancies", "itpo-careers", "dopt-vacancies", "upsc-advertisements", "upsc-active-examinations", "ssc-notice-board",
            "andaman-nicobar-erecruitment", "andaman-nicobar-vacancies",
            "chandigarh-recruitment", "chandigarh-public-notices-vacancies", "puducherry-recruitment",
            "dnh-ddd-recruitments", "dnh-district-vacancies", "lakshadweep-recruitment", "ladakh-administration",
            "tn-ariyalur-district-recruitment",
            "tn-chengalpattu-district-recruitment",
            "tn-chennai-district-recruitment",
            "tn-coimbatore-district-recruitment",
            "tn-cuddalore-district-recruitment",
            "tn-dharmapuri-district-recruitment",
            "tn-dindigul-district-recruitment",
            "tn-erode-district-recruitment",
            "tn-kallakurichi-district-recruitment",
            "tn-kancheepuram-district-recruitment",
            "tn-karur-district-recruitment",
            "tn-krishnagiri-district-recruitment",
            "tn-madurai-district-recruitment",
            "tn-nagapattinam-district-recruitment",
            "tn-kanniyakumari-district-recruitment",
            "tn-namakkal-district-recruitment",
            "tn-perambalur-district-recruitment",
            "tn-pudukkottai-district-recruitment",
            "tn-ramanathapuram-district-recruitment",
            "tn-sivaganga-district-recruitment",
            "tn-tenkasi-district-recruitment",
            "tn-thanjavur-district-recruitment",
            "tn-theni-district-recruitment",
            "tn-tiruvallur-district-recruitment",
            "tn-tiruvarur-district-recruitment",
            "tn-thoothukudi-district-recruitment",
            "tn-tiruchirappalli-district-recruitment",
            "tn-tirunelveli-district-recruitment",
            "tn-tirupathur-district-recruitment",
            "tn-tiruppur-district-recruitment",
            "tn-viluppuram-district-recruitment",
            "tn-virudhunagar-district-recruitment",
        ):
            with self.subTest(source_id=source_id):
                source = self.sources[source_id]
                self.assertTrue(source["enabled"])
                self.assertEqual(source["source_type"], "official_portal")
                self.assertTrue(source["domain_allowlist"])
                self.assertEqual(source["verification_mode"], "automatic_publication")

    def test_every_source_has_region_metadata(self):
        for source_id, source in self.sources.items():
            with self.subTest(source_id=source_id):
                self.assertTrue(source.get("region"), f"Missing region for {source_id}")
        self.assertEqual(self.sources["tnpsc"]["region"], "TN")
        self.assertEqual(self.sources["tn-chennai-district-recruitment"]["region"], "TN")
        self.assertEqual(self.sources["upsc"]["region"], "IN")
        self.assertEqual(self.sources["bpsc"]["region"], "IN-BR")


if __name__ == "__main__":
    unittest.main()
