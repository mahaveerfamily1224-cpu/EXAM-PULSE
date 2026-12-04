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
        self.assertEqual(manifest["version"], "0.7.0")
        icon = APP / manifest["icons"][0]["src"].removeprefix("./")
        self.assertTrue(icon.is_file(), "Manifest icon path must exist")
        ET.parse(icon)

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

    def test_launcher_generator_builds_transparent_adaptive_foreground_at_android_sizes(self):
        generator = (ROOT / "scripts/configure_android_native.py").read_text(encoding="utf-8")
        self.assertIn('adaptive_sizes = {"mdpi":108,"hdpi":162,"xhdpi":216,"xxhdpi":324,"xxxhdpi":432}', generator)
        self.assertIn('foreground_svg = re.sub(r\'<rect width="512" height="512" rx="112" fill="[^"]+"\\s*/>\'', generator)

    def test_tamil_nadu_verified_record_exists_in_master_data(self):
        master = json.loads((ROOT / "data/jobs.json").read_text(encoding="utf-8"))
        tn_jobs = [job for job in master["jobs"] if job.get("region") == "TN" and job.get("status") == "verified"]
        self.assertTrue(tn_jobs, "At least one manually verified Tamil Nadu recruitment should exist")

if __name__ == "__main__":
    unittest.main()
