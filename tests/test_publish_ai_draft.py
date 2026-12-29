import unittest
from datetime import date, datetime
from scripts.publish_ai_draft import build_ai_job


class PublishAiDraftTests(unittest.TestCase):
    def setUp(self):
        self.sources = [{
            "id": "tnpsc", "name": "TNPSC", "category": "tamil-nadu",
            "source_type": "official_portal", "enabled": True,
            "domain_allowlist": ["tnpsc.gov.in", "tnpscexams.in"]
        }]
        self.draft = {
            "status": "awaiting_human_approval", "publication_enabled": False,
            "source": {"id": "tnpsc", "verification_status": "verified_official"},
            "documents": [{"kind": "pdf", "url": "https://www.tnpsc.gov.in/notice.pdf"}],
            "validation": {"source_domain_verified": True, "warnings": []},
            "extracted": {
                "content_type": "vacancy", "organization": "TNPSC",
                "post_title": "Junior Assistant Recruitment", "notification_number": "01/2027",
                "vacancies": 120, "qualification": "12th pass",
                "age_limit": "18–32 years", "application_start": "2026-12-28",
                "application_end": "2027-01-20", "selection_process": "Written examination",
                "location": "Tamil Nadu",
                "official_notification_url": "https://www.tnpsc.gov.in/notice.pdf",
                "application_url": "https://tnpscexams.in/apply",
                "summary": "TNPSC Junior Assistant Recruitment. 120 vacancies.",
                "field_evidence": [
                    {"field":"notification_number","evidence":"Notification No. 01/2027"},
                    {"field":"vacancies","evidence":"Total vacancies: 120"},
                    {"field":"qualification","evidence":"12th pass"},
                    {"field":"application_end","evidence":"Last date: 20.01.2027"},
                    {"field":"application_url","evidence":"Apply Online: https://tnpscexams.in/apply"}
                ]
            }
        }
        self.now = datetime.fromisoformat("2026-12-29T10:00:00+05:30")

    def test_approved_draft_becomes_verified_manual_job(self):
        job = build_ai_job(self.draft, self.sources, [], "admin", 15,
                           today=date(2026, 12, 29), now=self.now)
        self.assertEqual(job["source_id"], "tnpsc")
        self.assertEqual(job["category"], "tamil-nadu")
        self.assertEqual(job["region"], "TN")
        self.assertEqual(job["vacancies"], 120)
        self.assertEqual(job["status"], "detected")
        self.assertEqual(job["publication_mode"], "manual")
        self.assertEqual(job["ai_review_issue"], 15)
        self.assertEqual(job["age_note"], "18–32 years")

    def test_unverified_source_cannot_be_published(self):
        draft = {**self.draft, "source": {"id":"tnpsc","verification_status":"pending_unverified"}}
        with self.assertRaisesRegex(ValueError, "not verified"):
            build_ai_job(draft, self.sources, [], "admin", 15,
                         today=date(2026, 12, 29), now=self.now)

    def test_missing_apply_link_evidence_blocks_publication(self):
        draft = {**self.draft, "extracted": {**self.draft["extracted"], "field_evidence":
            [x for x in self.draft["extracted"]["field_evidence"] if x["field"] != "application_url"]}}
        with self.assertRaisesRegex(ValueError, "application_url"):
            build_ai_job(draft, self.sources, [], "admin", 15,
                         today=date(2026, 12, 29), now=self.now)

    def test_missing_vacancy_count_blocks_publication(self):
        draft = {**self.draft, "extracted": {**self.draft["extracted"], "vacancies": None}}
        with self.assertRaisesRegex(ValueError, "vacancies"):
            build_ai_job(draft, self.sources, [], "admin", 15,
                         today=date(2026, 12, 29), now=self.now)

    def test_expired_draft_cannot_be_published(self):
        draft = {**self.draft, "extracted": {**self.draft["extracted"], "application_end": "2026-12-20"}}
        with self.assertRaisesRegex(ValueError, "deadline has already passed"):
            build_ai_job(draft, self.sources, [], "admin", 15,
                         today=date(2026, 12, 29), now=self.now)

    def test_unknown_location_is_blocked(self):
        draft = {**self.draft, "extracted": {**self.draft["extracted"], "location": "Multiple sites"}}
        with self.assertRaisesRegex(ValueError, "location does not identify"):
            build_ai_job(draft, self.sources, [], "admin", 15,
                         today=date(2026, 12, 29), now=self.now)


if __name__ == "__main__":
    unittest.main()
