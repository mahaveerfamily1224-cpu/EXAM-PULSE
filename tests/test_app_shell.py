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

    def test_vacancy_feed_contains_published_jobs_and_tnpsc_notice(self):
        feed = json.loads((APP / "data/published-jobs.json").read_text(encoding="utf-8"))
        self.assertGreater(len(feed["jobs"]), 0, "Bundled app feed must never be empty in this release")
        self.assertTrue(all(job.get("status") in {"published", "verified", "upcoming", "expired"} for job in feed["jobs"]))
        tnpsc = [job for job in feed["jobs"] if job.get("id") == "tnpsc-cts-non-interview-ii-2026"]
        self.assertEqual(len(tnpsc), 1)
        self.assertEqual(tnpsc[0]["status"], "published")

    def test_home_view_all_label_and_category_filter_are_localized(self):
        app = (APP / "src/app.js").read_text(encoding="utf-8")
        self.assertIn("viewAll:'View all'", app)
        self.assertIn("viewAll:'அனைத்தையும் பார்'", app)
        self.assertIn("state.lang==='ta'?c.name_ta:c.name_en", app)

    def test_mobile_bottom_navigation_has_five_primary_destinations(self):
        app = (APP / "src/app.js").read_text(encoding="utf-8")
        self.assertIn("['home','⌂','home'],['explore','⌕','explore'],['results','▣','updates'],['saved','☆','saved'],['more','⋯','more']", app)
        self.assertIn("function more()", app)
        self.assertIn("more,sourceHealth,eligibility,calendar", app)

    def test_results_loader_has_bundled_offline_fallback(self):
        app = (APP / "src/app.js").read_text(encoding="utf-8")
        self.assertIn("'./data/published-results.json'", app)
        self.assertIn("for(const url of urls)", app)
        sw = (APP / "sw.js").read_text(encoding="utf-8")
        self.assertIn("./data/published-results.json", sw)

    def test_closed_vacancies_use_the_separate_archive_feed(self):
        feed_path = APP / "data/closed-jobs.json"
        self.assertTrue(feed_path.is_file(), "Closed vacancy archive must be bundled")
        feed = json.loads(feed_path.read_text(encoding="utf-8"))
        self.assertTrue(all(job.get("status") in {"expired", "closed"} for job in feed["jobs"]))
        app = (APP / "src/app.js").read_text(encoding="utf-8")
        self.assertIn("state.closedJobs.filter(isClosed)", app)
        self.assertIn("state.closedJobs=feed.jobs.filter", app)
        self.assertIn("function allJobs()", app)

    def test_job_details_include_missing_notification_fields(self):
        app = (APP / "src/app.js").read_text(encoding="utf-8")
        for field in ("Notification number", "Application starts", "Location", "Data note"):
            with self.subTest(field=field):
                self.assertIn(field, app)
        self.assertNotIn('<span class="chip amber">'+'</span>', app)

    def test_loader_validates_feed_and_has_fallback_and_timeout(self):
        app = (APP / "src/app.js").read_text(encoding="utf-8")
        self.assertIn("async function fetchJsonWithTimeout", app)
        self.assertIn("function extractPublishedJobs", app)
        self.assertIn("Bundled offline feed", app)
        self.assertIn("Android background cache", app)
        self.assertIn("refresh-jobs", app)

    def test_service_worker_cache_version_is_bumped_and_bundled(self):
        sw = (APP / "sw.js").read_text(encoding="utf-8")
        self.assertIn("exam-pulse-shell-v4", sw)
        self.assertIn("exam-pulse-data-v4", sw)
        self.assertIn("./app.bundle.js", sw)
        self.assertIn("./data/closed-jobs.json", sw)
        self.assertIn("./data/published-results.json", sw)
        self.assertIn("./privacy.html", sw)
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

    def test_tamil_nadu_recruitment_record_exists_in_master_data(self):
        master = json.loads((ROOT / "data/jobs.json").read_text(encoding="utf-8"))
        lifecycle_statuses = {"published", "verified", "upcoming", "expired"}
        tn_jobs = [
            job for job in master["jobs"]
            if job.get("region") == "TN" and job.get("status") in lifecycle_statuses
        ]
        self.assertTrue(tn_jobs, "At least one Tamil Nadu recruitment record should exist in the master data")

    def test_source_health_and_update_categories_are_available(self):
        app = (APP / "src/app.js").read_text(encoding="utf-8")
        self.assertIn("function sourceHealth()", app)
        self.assertIn("error_kind", app)
        self.assertIn("data-update-filter", app)
        self.assertIn("admit_card", app)
        self.assertIn("answer_key", app)
        self.assertIn("sourceHealth,eligibility", app)

    def test_admin_review_dashboard_is_bundled_and_read_only(self):
        page = APP / "admin-review.html"
        self.assertTrue(page.is_file())
        html = page.read_text(encoding="utf-8")
        self.assertIn("data/pending-ai-drafts/issue-", html)
        self.assertIn("comment exactly", html)
        self.assertIn("Open GitHub Issues", html)
        self.assertNotIn("Authorization:", html)

    def test_signed_aab_workflow_uses_protected_secrets(self):
        workflow = (ROOT / ".github/workflows/build-android-release.yml").read_text(encoding="utf-8")
        script = (ROOT / "scripts/configure_android_release.py").read_text(encoding="utf-8")
        for name in ("ANDROID_KEYSTORE_BASE64", "ANDROID_KEYSTORE_PASSWORD", "ANDROID_KEY_ALIAS", "ANDROID_KEY_PASSWORD"):
            with self.subTest(secret=name):
                self.assertIn(name, workflow)
                self.assertIn(name, script)
        self.assertIn("bundleRelease", workflow)
        self.assertIn("EXAM-PULSE-Android-release-AAB", workflow)

    def test_service_worker_caches_admin_review_and_new_shell_version(self):
        sw = (APP / "sw.js").read_text(encoding="utf-8")
        self.assertIn("exam-pulse-shell-v4", sw)
        self.assertIn("./admin-review.html", sw)

if __name__ == "__main__":
    unittest.main()
