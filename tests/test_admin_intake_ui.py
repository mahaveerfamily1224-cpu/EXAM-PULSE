from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "app"


class AdminIntakeUiTests(unittest.TestCase):
    def test_admin_page_has_https_url_form_and_no_client_secret(self):
        page = (APP / "admin.html").read_text(encoding="utf-8")
        self.assertIn('id="job-url"', page)
        self.assertIn('type="url"', page)
        self.assertIn("parsed.protocol!=='https:'", page)
        self.assertIn("issues/new?", page)
        self.assertNotIn("GITHUB_TOKEN", page)
        self.assertNotIn("ghp_", page)

    def test_profile_links_to_admin_intake(self):
        app = (APP / "src/app.js").read_text(encoding="utf-8")
        self.assertIn("./admin.html", app)

    def test_admin_page_is_in_service_worker_shell(self):
        sw = (APP / "sw.js").read_text(encoding="utf-8")
        self.assertIn("'./admin.html'", sw)

    def test_issue_workflow_is_owner_only_and_review_only(self):
        workflow = (ROOT / ".github/workflows/ai-job-url-intake.yml").read_text(encoding="utf-8")
        self.assertIn("author_association == 'OWNER'", workflow)
        self.assertIn("publication_enabled", (ROOT / "scripts/ai_extract_job.py").read_text(encoding="utf-8"))
        self.assertIn("has NOT been published", workflow)


if __name__ == "__main__":
    unittest.main()
