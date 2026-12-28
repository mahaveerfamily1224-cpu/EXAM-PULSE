import importlib.util, unittest
from unittest.mock import patch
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
 def test_pdf_deadline_uses_sibling_official_apply_link_from_landing_page(self):
  landing='<a href="/notice.pdf">Details</a><a href="/apply-online">Portal</a>'
  def fake_resource(source,url):
   if url.endswith("apply-online"):
    return url,"text/html",b"<html></html>"
   return url,"application/pdf",b"%PDF-test"
  with patch.object(m,"fetch",return_value=landing), patch.object(m,"fetch_resource",side_effect=fake_resource), patch.object(m,"parse_pdf_text",return_value="Recruitment of Junior Assistant. Last date to apply 31/12/2026."), patch.object(m,"parse_pdf_links",return_value=[]):
   leads=m.scan_source(self.source,"now")
  dated=[x for x in leads if x.get("observed_application_end")]
  self.assertEqual(len(dated),1)
  self.assertEqual(dated[0]["observed_application_end"],"2026-12-31")
  self.assertTrue(any("apply-online" in x["url"] for x in dated[0]["detected_link_labels"]))
 def test_detail_lead_rejects_missing_application_link(self):
  text="Recruitment of Junior Assistant. Last date to apply 31/12/2026."
  lead=m.detail_lead(self.source,"https://www.tnpsc.gov.in/notice.pdf",text,[("Official Notification PDF","https://www.tnpsc.gov.in/notice.pdf")],"now")
  self.assertIsNone(lead)
if __name__=="__main__": unittest.main()
