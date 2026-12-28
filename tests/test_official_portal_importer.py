import importlib.util
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("official_importer",ROOT/"scripts/import_official_portal_jobs.py")
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

class OfficialImporterTests(unittest.TestCase):
    def setUp(self):
        self.sources=[{
            "id":"tnpsc","name":"Tamil Nadu Public Service Commission",
            "category":"tamil-nadu","source_type":"official_portal","enabled":True,
            "domain_allowlist":["tnpsc.gov.in","tnpscexams.in"]
        }]
    def test_apply_and_notice_are_detected_from_urls_even_when_labels_are_generic(self):
        leads=[{
            "id":"official-test-1","discovery_source":"official_portal_monitor",
            "source_id":"tnpsc","status":"detected",
            "title":"Recruitment of Junior Assistant",
            "row_text":"Recruitment of Junior Assistant",
            "observed_application_start":"2026-12-01",
            "observed_application_end":"2027-01-15",
            "detected_link_labels":[
                {"label":"Details","url":"https://tnpscexams.in/apply-online"},
                {"label":"Download","url":"https://www.tnpsc.gov.in/notification.pdf"}
            ],
            "last_seen_at":"2026-12-28T00:00:00Z"
        }]
        jobs,stats=m.import_leads([],leads,self.sources,today=__import__("datetime").date(2026,12,28))
        self.assertEqual(stats["added"],1)
        self.assertEqual(len(jobs),1)
        self.assertEqual(jobs[0]["application_url"],"https://tnpscexams.in/apply-online")
        self.assertEqual(jobs[0]["official_notification_url"],"https://www.tnpsc.gov.in/notification.pdf")
    def test_rejects_pdf_even_when_anchor_says_apply(self):
        self.assertFalse(m.is_application_destination("https://ibpsreg.ibps.in/x/uploads/loadpdf.php?file=a", "Apply Online"))
        self.assertFalse(m.is_application_destination("https://ibpsreg.ibps.in/notice.pdf", "Apply"))

    def test_clean_title_removes_popup_javascript(self):
        title=m.clean_title({"row_text":"Recruitment for the post of Officer (Finance) E1 Grade function mypopup(url,width,height) { window.open(url); }"})
        self.assertEqual(title,"Recruitment for the post of Officer (Finance) E1 Grade")

    def test_deduplicates_same_official_notice_across_sources(self):
        rows=[{"id":"a","organization":"IBPS","post_title":"Officer Recruitment","official_notification_url":"https://ibps.in/notice.pdf"},
              {"id":"b","organization":"IBPS","post_title":"Officer Recruitment","official_notification_url":"https://ibps.in/notice.pdf"}]
        self.assertEqual(len(m.deduplicate_records(rows)),1)

    def test_rejects_application_url_outside_source_allowlist(self):
        leads=[{
            "id":"official-test-2","discovery_source":"official_portal_monitor",
            "source_id":"tnpsc","status":"detected",
            "title":"Recruitment of Junior Assistant",
            "row_text":"Recruitment of Junior Assistant",
            "observed_application_end":"2027-01-15",
            "detected_link_labels":[
                {"label":"Apply Online","url":"https://fake.example/apply"},
                {"label":"Official Notification PDF","url":"https://www.tnpsc.gov.in/notification.pdf"}
            ]
        }]
        jobs,stats=m.import_leads([],leads,self.sources,today=__import__("datetime").date(2026,12,28))
        self.assertEqual(stats["added"],0)
        self.assertEqual(jobs,[])
if __name__=="__main__":
    unittest.main()
