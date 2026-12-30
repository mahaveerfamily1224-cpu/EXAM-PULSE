import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import result_monitor

class ResultMonitorTests(unittest.TestCase):
 def test_result_classification(self):
  self.assertEqual(result_monitor.classify("Download Score Card"),"scorecard")
  self.assertEqual(result_monitor.classify("Final Merit List"),"merit_list")
  self.assertEqual(result_monitor.classify("Provisional Answer Key"),"answer_key")
  self.assertEqual(result_monitor.classify("Final Answer Key Result"),"answer_key")
  self.assertEqual(result_monitor.classify("Download Admit Card"),"admit_card")
  self.assertEqual(result_monitor.classify("Hall Ticket Released"),"admit_card")
  self.assertEqual(result_monitor.classify("Interview Call Letter"),"admit_card")
  self.assertEqual(result_monitor.classify("Cut-off Marks"),"cutoff")
  self.assertEqual(result_monitor.classify("Final Result"),"result")
 def test_only_official_https_links_are_collected(self):
  source={"id":"test-board","name":"Test Board","url":"https://official.gov.in/","domain_allowlist":["official.gov.in"]}
  html='<a href="/results/notice.pdf">Final Result</a><a href="https://evil.example/result">Result mirror</a><a href="http://official.gov.in/result">HTTP result</a><a href="/careers">Careers</a>'
  found=result_monitor.extract_html(source,html,"2026-12-12T00:00:00+00:00")
  self.assertEqual(len(found),1)
  self.assertEqual(found[0]["result_type"],"result")
  self.assertEqual(found[0]["status"],"needs_review")
  self.assertTrue(found[0]["verification_required"])


 def test_scan_retries_transient_network_failure(self):
  from unittest.mock import Mock, patch
  import urllib.error
  response=Mock()
  response.__enter__=Mock(return_value=response)
  response.__exit__=Mock(return_value=False)
  response.geturl.return_value="https://official.gov.in/"
  response.headers=Mock()
  response.headers.get.return_value="text/html"
  response.headers.get_content_charset.return_value="utf-8"
  response.read.return_value=b'<a href="/results/notice.pdf">Final Result</a>'
  opener=Mock(side_effect=[urllib.error.URLError("temporary timeout"),response])
  source={"id":"test-board","name":"Test Board","url":"https://official.gov.in/","domain_allowlist":["official.gov.in"]}
  with patch.object(result_monitor.time,"sleep"):
   found=result_monitor.scan(source,"2026-12-12T00:00:00+00:00",opener=opener)
  self.assertEqual(opener.call_count,2)
  self.assertEqual(len(found),1)
  self.assertEqual(found[0]["status"],"needs_review")

 def test_scan_does_not_retry_forbidden_response(self):
  from unittest.mock import Mock
  import urllib.error
  opener=Mock(side_effect=urllib.error.HTTPError("https://official.gov.in/",403,"Forbidden",{},None))
  source={"id":"test-board","name":"Test Board","url":"https://official.gov.in/","domain_allowlist":["official.gov.in"]}
  with self.assertRaises(urllib.error.HTTPError):
   result_monitor.scan(source,"2026-12-12T00:00:00+00:00",opener=opener)
  self.assertEqual(opener.call_count,1)

if __name__=="__main__": unittest.main()
