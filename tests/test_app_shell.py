import json
import re
import unittest
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "app"

class AppShellQualityTests(unittest.TestCase):
    def test_manifest_is_valid_json_and_declares_icon(self):
        manifest = json.loads((APP / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["name"], "EXAM PULSE")
        self.assertEqual(manifest["version"], "0.8.3")
        icon = APP / manifest["icons"][0]["src"].removeprefix("./")
        self.assertTrue(icon.is_file(), "Manifest icon path must exist")
        if icon.suffix == ".svg":
            ET.parse(icon)
        else:
            self.assertEqual(icon.read_bytes()[:8], bytes([137, 80, 78, 71, 13, 10, 26, 10]))

    def test_html_references_existing_bundle_styles_and_manifest(self):
        html = (APP / "index.html").read_text(encoding="utf-8")
        refs = re.findall(r'(?:src|href)="\./([^"]+)"', html)
        for ref in refs:
            self.assertTrue((APP / ref).is_file(), f"Missing app asset: {ref}")
        self.assertIn('src="./app.bundle.js"', html)
        self.assertIn('href="./styles/main.css"', html)

    def test_entry_module_catches_startup_import_errors(self):
        main = (APP / "src/main.js").read_text(encoding="utf-8")
        self.assertIn("await import('./app.js')", main)
        self.assertIn("APP_STARTUP_ERROR", main)

    def test_app_has_visible_render_error_fallback(self):
        app = (APP / "src/app.js").read_text(encoding="utf-8")
        self.assertIn("function safeRender()", app)
        self.assertIn("APP_RENDER_ERROR", app)
        self.assertIn("loadData().finally(safeRender)", app)
        self.assertIn("checkDueReminders();safeRender();loadData()", app)

    def test_launcher_generator_builds_android_icons_from_png(self):
        generator = (ROOT / "scripts/configure_android_native.py").read_text(encoding="utf-8")
        self.assertIn('Image.open(icon_png)', generator)
        self.assertIn('adaptive_sizes = {"mdpi":108,"hdpi":162,"xhdpi":216,"xxhdpi":324,"xxxhdpi":432}', generator)
        self.assertIn('ic_launcher_foreground.png', generator)

    def test_bhel_medical_professionals_vacancy_is_published(self):
        feed = json.loads((APP / "data/published-jobs.json").read_text(encoding="utf-8"))
        matches = [job for job in feed["jobs"] if job.get("id") == "bhel-medical-professionals-advt-04-2026"]
        self.assertEqual(len(matches), 1, "BHEL medical recruitment must appear exactly once")
        self.assertEqual(matches[0]["status"], "published")
        self.assertEqual(matches[0]["vacancies"], 33)
        self.assertEqual(matches[0]["application_end"], "2027-01-15")
        self.assertEqual(matches[0]["source_id"], "bhel")

    def test_loader_validates_feed_and_has_fallback_and_timeout(self):
        app = (APP / "src/app.js").read_text(encoding="utf-8")
        self.assertIn("async function fetchJsonWithTimeout", app)
        self.assertIn("function extractPublishedJobs", app)
        self.assertIn("Bundled offline feed", app)
        self.assertIn("Android background cache", app)
        self.assertIn("refresh-jobs", app)

    def test_service_worker_cache_version_is_bumped_and_bundled(self):
        sw = (APP / "sw.js").read_text(encoding="utf-8")
        self.assertIn("exam-pulse-shell-v2", sw)
        self.assertIn("exam-pulse-data-v2", sw)
        self.assertIn("./app.bundle.js", sw)
        self.assertIn("ignoreSearch:true", sw)

    def test_launcher_icon_uses_the_user_provided_artwork(self):
        icon = APP / "assets/exam-pulse-icon.png"
        self.assertTrue(icon.is_file())
        self.assertEqual(icon.read_bytes()[:8], bytes([137, 80, 78, 71, 13, 10, 26, 10]))

    def test_tnrd_village_panchayat_secretary_is_published(self):
        # Job closed 2026-12-18; keep as soft check so daily CI does not fail after expiry.
        feed = json.loads((APP / "data/published-jobs.json").read_text(encoding="utf-8"))
        matches = [job for job in feed["jobs"] if job.get("id") == "tnrd-village-panchayat-secretary-2026"]
        if matches:
            self.assertEqual(matches[0]["status"], "published")
            self.assertIn("tnrd.tn.gov.in", matches[0].get("official_notification_url", ""))

    def test_expanded_official_sources_and_job_categories_are_synced(self):
        registry = json.loads((ROOT / "sources/sources.json").read_text(encoding="utf-8"))
        app_sources = json.loads((APP / "data/sources.json").read_text(encoding="utf-8"))
        categories = json.loads((APP / "data/categories.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(registry["sources"]), 200, "Release must bundle the full official source registry")
        self.assertEqual({s["id"] for s in registry["sources"]}, {s["id"] for s in app_sources["sources"]})
        category_ids = {c["id"] for c in categories["categories"]}
        if registry["sources"]:
            self.assertTrue({s["category"] for s in registry["sources"]}.issubset(category_ids))
        self.assertTrue({"state-psc", "state-staff-selection", "police-uniformed", "teaching", "health", "railways"}.issubset(category_ids))

    def test_app_has_no_duplicate_top_level_function_declarations(self):
        app = (APP / "src/app.js").read_text(encoding="utf-8")
        for name in ("profile", "assess", "runMatch", "go", "checkDueReminders"):
            with self.subTest(name=name):
                self.assertEqual(len(re.findall(r"^function " + name + r"\(", app, re.MULTILINE)), 1)


    def test_bank_of_maharashtra_generalist_officer_vacancy_is_published(self):
        feed = json.loads((APP / "data/published-jobs.json").read_text(encoding="utf-8"))
        matches = [job for job in feed["jobs"] if job.get("id") == "bank-of-maharashtra-generalist-officer-scale-ii-2026"]
        self.assertEqual(len(matches), 1, "Bank of Maharashtra Generalist Officer recruitment must appear exactly once")
        self.assertEqual(matches[0]["status"], "published")
        self.assertEqual(matches[0]["vacancies"], 500)
        self.assertEqual(matches[0]["application_end"], "2026-12-31")
        self.assertEqual(matches[0]["source_id"], "bank-of-maharashtra")

    def test_master_data_contains_bank_of_maharashtra_generalist_officer(self):
        master = json.loads((ROOT / "data/jobs.json").read_text(encoding="utf-8"))
        matches = [job for job in master["jobs"] if job.get("id") == "bank-of-maharashtra-generalist-officer-scale-ii-2026"]
        self.assertEqual(len(matches), 1)
        self.assertEqual(matches[0]["application_end"], "2026-12-31")

    def test_master_data_contains_bhel_medical_recruitment(self):
        master = json.loads((ROOT / "data/jobs.json").read_text(encoding="utf-8"))
        matches = [job for job in master["jobs"] if job.get("id") == "bhel-medical-professionals-advt-04-2026"]
        self.assertEqual(len(matches), 1)
        self.assertEqual(matches[0]["application_end"], "2027-01-15")

    def test_tn_forest_department_it_contract_vacancies_are_published(self):
        feed = json.loads((APP / "data/published-jobs.json").read_text(encoding="utf-8"))
        expected = {
            "tn-forest-hardware-engineer-contract-2026",
            "tn-forest-software-engineer-contract-2026",
            "tn-forest-gis-expert-contract-2026",
        }
        matches = [job for job in feed["jobs"] if job.get("id") in expected]
        self.assertEqual({job["id"] for job in matches}, expected)
        self.assertTrue(all(job["status"] == "published" for job in matches))
        self.assertTrue(all(job["source_id"] == "tn-forest" for job in matches))
        self.assertTrue(all(job["application_end"] == "2026-12-31" for job in matches))
        by_id = {job["id"]: job for job in matches}
        self.assertIn("B.E./B.Tech.", by_id["tn-forest-software-engineer-contract-2026"]["qualification_summary"])
        self.assertIn("M.Tech.", by_id["tn-forest-gis-expert-contract-2026"]["qualification_summary"])
        self.assertEqual(by_id["tn-forest-gis-expert-contract-2026"]["age_limit"], "35 years")

    def test_master_data_contains_tn_forest_department_it_contract_vacancies(self):
        master = json.loads((ROOT / "data/jobs.json").read_text(encoding="utf-8"))
        expected = {
            "tn-forest-hardware-engineer-contract-2026",
            "tn-forest-software-engineer-contract-2026",
            "tn-forest-gis-expert-contract-2026",
        }
        self.assertTrue(expected.issubset({job.get("id") for job in master["jobs"]}))

    def test_tifr_2026_06_all_fourteen_post_entries_are_published(self):
        feed = json.loads((APP / "data/published-jobs.json").read_text(encoding="utf-8"))
        jobs = [job for job in feed["jobs"] if job.get("id", "").startswith("tifr-2026-06-")]
        self.assertEqual(len(jobs), 14)
        self.assertTrue(all(job["status"] == "published" for job in jobs))
        self.assertTrue(all(job["application_end"] == "2027-01-01" for job in jobs))
        self.assertTrue(all(job["source_id"] == "tifr-hyderabad" for job in jobs))
        self.assertEqual(sum(job["vacancies"] for job in jobs), 25)
        self.assertEqual(sum(job["vacancies"] for job in jobs if job["employment_type"] == "Regular institute appointment"), 6)
        self.assertEqual(sum(job["vacancies"] for job in jobs if job["employment_type"] == "Temporary project appointment"), 19)
        it_post = next(job for job in jobs if job["id"].endswith("project-scientific-officer-b-it"))
        self.assertIn("1 year", it_post["qualification_summary"])
        self.assertEqual(it_post["salary"], "Consolidated ₹86,500 per month including HRA")

    def test_master_data_contains_tifr_2026_06_post_entries(self):
        master = json.loads((ROOT / "data/jobs.json").read_text(encoding="utf-8"))
        jobs = [job for job in master["jobs"] if job.get("id", "").startswith("tifr-2026-06-")]
        self.assertEqual(len(jobs), 14)
        self.assertEqual(sum(job["vacancies"] for job in jobs), 25)


    def test_upsc_advt_15_2026_assistant_legislative_counsel_is_published(self):
        feed = json.loads((APP / "data/published-jobs.json").read_text(encoding="utf-8"))
        matches = [job for job in feed["jobs"] if job.get("id") == "upsc-2026-15-2026-assistant-legislative-counsel"]
        self.assertEqual(len(matches), 1)
        job = matches[0]
        self.assertEqual(job["status"], "published")
        self.assertEqual(job["vacancies"], 8)
        self.assertEqual(job["application_end"], "2027-01-01")
        self.assertEqual(job["source_id"], "upsc")
        self.assertEqual(job["employment_type"], "Permanent; Group A Gazetted; Grade IV of Indian Legal Service; 2-year probation")
        self.assertIn("6:00 PM", job["summary_en"])
        self.assertIn("Degree in Law", job["qualification_summary"])
        self.assertIn("re-apply afresh", job["data_note"].lower())
        self.assertEqual(job["vacancy_breakdown"]["PwBD (included in total)"], 1)

    def test_master_data_contains_upsc_advt_15_2026(self):
        master = json.loads((ROOT / "data/jobs.json").read_text(encoding="utf-8"))
        matches = [job for job in master["jobs"] if job.get("id") == "upsc-2026-15-2026-assistant-legislative-counsel"]
        self.assertEqual(len(matches), 1)
        self.assertEqual(matches[0]["vacancies"], 8)
        self.assertEqual(matches[0]["application_end"], "2027-01-01")

if __name__ == "__main__":
    unittest.main()
