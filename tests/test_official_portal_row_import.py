import importlib.util, unittest
from datetime import date
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("official_row_import",ROOT/"scripts/import_official_portal_jobs.py")
m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

class OfficialPortalRowImportTests(unittest.TestCase):
 def setUp(self):
  self.source={"id":"tnpsc","name":"TNPSC","category":"tamil-nadu","source_type":"official_portal","enabled":True,"domain_allowlist":["tnpsc.gov.in"]}
  self.lead={"id":"official-a","discovery_source":"official_portal_monitor","source_id":"tnpsc","title":"Apply Online","row_text":"Recruitment of Junior Assistant – 12 posts. Application Start Date: 01/12/2026 Last Date to Apply: 31/12/2026","observed_application_start":"2026-12-01","observed_application_end":"2026-12-31","detected_link_labels":[{"label":"Notification PDF","url":"https://www.tnpsc.gov.in/notice.pdf"},{"label":"Apply Online","url":"https://www.tnpsc.gov.in/apply"}],"last_seen_at":"2026-12-28"}
 def test_imports_only_date_complete_official_row(self):
  jobs,stats=m.import_leads([], [self.lead], [self.source], today=date(2026,12,28))
  self.assertEqual(stats["added"],1); self.assertEqual(jobs[0]["application_url"],"https://www.tnpsc.gov.in/apply")
  self.assertEqual(jobs[0]["application_end"],"2026-12-31")
 def test_missing_apply_link_is_skipped(self):
  lead={**self.lead,"detected_link_labels":[self.lead["detected_link_labels"][0]]}
  jobs,stats=m.import_leads([], [lead], [self.source], today=date(2026,12,28))
  self.assertEqual(stats["added"],0)
 def test_expired_deadline_is_skipped(self):
  lead={**self.lead,"observed_application_end":"2026-12-01"}
  jobs,stats=m.import_leads([], [lead], [self.source], today=date(2026,12,28))
  self.assertEqual(stats["added"],0)
 def test_external_apply_link_is_skipped(self):
  lead={**self.lead,"detected_link_labels":[self.lead["detected_link_labels"][0],{"label":"Apply Online","url":"https://fake.example/apply"}]}
  jobs,stats=m.import_leads([], [lead], [self.source], today=date(2026,12,28))
  self.assertEqual(stats["added"],0)

if __name__=="__main__": unittest.main()
