import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import result_monitor

class ResultMonitorTests(unittest.TestCase):
 def test_result_classification(self):
  self.assertEqual(result_monitor.classify("Download Score Card"),"scorecard")
  self.assertEqual(result_monitor.classify("Final Merit List"),"merit_list")
  self.assertEqual(result_monitor.classify("Provisional Answer Key"),"answer_key")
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

if __name__=="__main__": unittest.main()
