import importlib.util, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("official_discovery",ROOT/"scripts/discover_official_portals.py")
m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
class Tests(unittest.TestCase):
 def setUp(self):
  self.source={"id":"tnpsc","name":"TNPSC","url":"https://www.tnpsc.gov.in/","recruitment_url":"https://www.tnpsc.gov.in/English/Notification1.aspx","domain_allowlist":["tnpsc.gov.in"]}
 def test_official_notice_is_queued_for_automatic_processing(self):
  leads=m.extract_candidates(self.source,'<a href="/English/notification.pdf">Recruitment Notification</a>',"now")
  self.assertEqual(len(leads),1); self.assertEqual(leads[0]["status"],"detected")
  self.assertEqual(leads[0]["detected_official_links"][0]["source_id"],"tnpsc")
  self.assertNotIn("source_type",leads[0])
 def test_external_and_http_links_rejected(self):
  html='<a href="https://fake.example/recruitment">Recruitment</a><a href="http://www.tnpsc.gov.in/notice">Notification</a>'
  self.assertEqual(m.extract_candidates(self.source,html,"now"),[])
 def test_unrelated_links_ignored(self):
  self.assertEqual(m.extract_candidates(self.source,'<a href="/contact">Contact Us</a>',"now"),[])
 def test_extracts_deadline_from_official_notice_text(self):
  start,end=m.date_from_document("Online application starts 01 December 2026. Last date to apply: 31 December 2026.")
  self.assertEqual(start,"2026-12-01"); self.assertEqual(end,"2026-12-31")
 def test_detail_lead_requires_official_apply_and_notice_links(self):
  text="Recruitment of Junior Assistant. Last date to apply 31/12/2026."
  links=[("Official Notification PDF","https://www.tnpsc.gov.in/notice.pdf"),("Apply Online","https://www.tnpsc.gov.in/apply")]
  lead=m.detail_lead(self.source,"https://www.tnpsc.gov.in/notice.pdf",text,links,"now")
  self.assertIsNotNone(lead); self.assertEqual(lead["observed_application_end"],"2026-12-31")
 def test_detail_lead_rejects_missing_application_link(self):
  text="Recruitment of Junior Assistant. Last date to apply 31/12/2026."
  lead=m.detail_lead(self.source,"https://www.tnpsc.gov.in/notice.pdf",text,[("Official Notification PDF","https://www.tnpsc.gov.in/notice.pdf")],"now")
  self.assertIsNone(lead)
if __name__=="__main__": unittest.main()
