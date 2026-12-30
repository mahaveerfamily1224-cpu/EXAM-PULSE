import importlib.util
import sys
import unittest
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
spec = importlib.util.spec_from_file_location("publisher", ROOT / "scripts/publisher.py")
publisher = importlib.util.module_from_spec(spec)
spec.loader.exec_module(publisher)


class PublisherExpiryTests(unittest.TestCase):
    def test_past_deadline_is_expired(self):
        jobs = [{"id": "old", "status": "detected", "post_title": "Recruitment of Junior Assistant", "application_end": "2026-12-05", "application_url": "https://recruit.example/apply"}]
        published, expired, skipped = publisher.split_current_jobs(jobs, today=date(2026, 12, 7))
        self.assertEqual(published, [])
        self.assertEqual(expired, ["old"])
        self.assertEqual(skipped, [])
        self.assertEqual(jobs[0]["status"], "expired")

    def test_deadline_today_is_auto_published_without_review_metadata(self):
        jobs = [{"id": "today", "status": "needs_review", "post_title": "Recruitment of Junior Assistant", "application_end": "2026-12-07", "application_url": "https://recruit.example/apply"}]
        published, expired, skipped = publisher.split_current_jobs(jobs, today=date(2026, 12, 7))
        self.assertEqual(len(published), 1)
        self.assertEqual(published[0]["status"], "published")
        self.assertEqual(published[0]["publication_mode"], "automatic")
        self.assertEqual(expired, [])
        self.assertEqual(skipped, [])

    def test_future_deadline_is_auto_published(self):
        jobs = [{"id": "future", "status": "detected", "post_title": "Recruitment of Junior Assistant", "application_end": "2026-12-18", "application_url": "https://recruit.example/apply"}]
        published, expired, skipped = publisher.split_current_jobs(jobs, today=date(2026, 12, 7))
        self.assertEqual(len(published), 1)
        self.assertEqual(expired, [])
        self.assertEqual(skipped, [])

    def test_future_application_start_is_kept_in_public_feed_as_upcoming(self):
        jobs = [{"id": "upcoming", "status": "detected", "post_title": "Recruitment of Junior Assistant",
                 "application_start": "2026-12-12", "application_end": "2026-12-28",
                 "application_url": "https://recruit.example/apply"}]
        published, expired, skipped = publisher.split_current_jobs(jobs, today=date(2026, 12, 7))
        self.assertEqual([job["id"] for job in published], ["upcoming"])
        self.assertEqual(published[0]["status"], "upcoming")
        self.assertEqual(expired, [])
        self.assertEqual(skipped, [])

    def test_closed_archive_keeps_expired_jobs_with_official_notice(self):
        jobs = [{"id": "old", "status": "expired", "post_title": "Recruitment of Junior Assistant",
                 "application_end": "2026-12-05", "application_url": "https://recruit.example/apply",
                 "official_notification_url": "https://recruit.example/notice.pdf"}]
        archived = publisher.split_closed_jobs(jobs, today=date(2026, 12, 7))
        self.assertEqual([job["id"] for job in archived], ["old"])
        self.assertEqual(archived[0]["status"], "expired")

    def test_closed_archive_excludes_rejected_and_records_without_official_notice(self):
        jobs = [
            {"id": "rejected", "status": "rejected", "post_title": "Recruitment of Junior Assistant",
             "application_end": "2026-12-05", "official_notification_url": "https://recruit.example/notice.pdf"},
            {"id": "no-notice", "status": "expired", "post_title": "Recruitment of Junior Assistant",
             "application_end": "2026-12-05"},
        ]
        self.assertEqual(publisher.split_closed_jobs(jobs, today=date(2026, 12, 7)), [])

    def test_notification_pdf_is_not_an_application_destination(self):
        job={"id":"bad-link","status":"detected","application_end":"2027-01-10",
             "application_url":"https://ibpsreg.ibps.in/x/uploads/loadpdf.php?file=a",
             "official_notification_url":"https://ibpsreg.ibps.in/x/uploads/loadpdf.php?file=a",
             "post_title":"Recruitment of Officer"}
        published,expired,skipped=publisher.split_current_jobs([job],today=date(2026,12,28))
        self.assertEqual(published,[])
        self.assertEqual(skipped,["bad-link"])

    def test_popup_javascript_is_removed_from_title(self):
        self.assertEqual(publisher.clean_public_title("Recruitment of Officer function mypopup(url) { window.open(url); }"),"Recruitment of Officer")

    def test_deduplicate_cleans_script_noise_from_ids_and_summaries(self):
        rows = [{
            "id": "official-ibps-recruitment-officer-function-mypopup-url-width",
            "post_title": "Recruitment of Officer",
            "summary_en": "Recruitment of Officer function mypopup(url) { window.open(url); }",
            "summary_ta": "அறிவிப்பு function mypopup(url) { window.open(url); }",
            "data_note": "Official notice function popup(url) { document.write(url); }",
            "official_notification_url": "https://ibps.in/notice.pdf",
        }]
        cleaned = publisher.deduplicate_jobs(rows)[0]
        self.assertEqual(cleaned["id"], "official-ibps-recruitment-officer")
        self.assertNotIn("mypopup", cleaned["summary_en"])
        self.assertNotIn("mypopup", cleaned["summary_ta"])
        self.assertNotIn("function popup", cleaned["data_note"])

    def test_invalid_apply_link_moves_stale_published_record_to_review(self):
        jobs = [{
            "id": "stale", "status": "published", "post_title": "Recruitment of Officer",
            "application_end": "2027-01-20",
            "application_url": "https://ibpsreg.ibps.in/x/uploads/loadpdf.php?file=notice",
            "official_notification_url": "https://ibpsreg.ibps.in/x/uploads/loadpdf.php?file=notice",
        }]
        published, expired, skipped = publisher.split_current_jobs(jobs, today=date(2026, 12, 30))
        self.assertEqual(published, [])
        self.assertEqual(jobs[0]["status"], "needs_review")
        self.assertEqual(skipped, ["stale"])

    def test_same_notice_is_deduplicated(self):
        rows=[{"id":"a","organization":"IBPS","post_title":"Officer Recruitment","official_notification_url":"https://ibps.in/notice.pdf"},
              {"id":"b","organization":"IBPS","post_title":"Officer Recruitment","official_notification_url":"https://ibps.in/notice.pdf"}]
        self.assertEqual(len(publisher.deduplicate_jobs(rows)),1)

    def test_missing_or_invalid_deadline_is_not_assumed_open(self):
        for value in (None, "", "not-a-date"):
            with self.subTest(value=value):
                published, expired, skipped = publisher.split_current_jobs(
                    [{"id": "unknown", "status": "detected", "post_title": "Recruitment of Junior Assistant", "application_end": value, "application_url": "https://recruit.example/apply"}],
                    today=date(2026, 12, 7),
                )
                self.assertEqual(published, [])
                self.assertEqual(expired, [])
                self.assertEqual(skipped, ["unknown"])


if __name__ == "__main__":
    unittest.main()
