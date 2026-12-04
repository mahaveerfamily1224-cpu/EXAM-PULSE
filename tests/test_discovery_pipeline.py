import importlib.util
import unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("discover_jobs",ROOT/"scripts/discover_jobs.py")
module=importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)

SOURCES=[
 {"id":"tnpsc","name":"TNPSC","enabled":True,"domain_allowlist":["tnpsc.gov.in"]},
 {"id":"upsc","name":"UPSC","enabled":True,"domain_allowlist":["upsc.gov.in"]},
]

class DiscoveryPipelineTests(unittest.TestCase):
 def test_only_allowlisted_official_links_are_detected(self):
  post={"slug":"test-notice","link":"https://tamilanguide.in/test-notice/",
        "title":{"rendered":"Test recruitment"},
        "content":{"rendered":'<p>Recruitment</p><a href="https://tnpsc.gov.in/notification.pdf">Notice</a><a href="https://fake.example/apply">Apply</a>'},
        "date":"2026-12-04T00:00:00"}
  lead=module.parse_post(post,SOURCES,"2026-12-04T00:00:00+00:00")
  self.assertEqual(lead["status"],"needs_review")
  self.assertEqual([x["source_id"] for x in lead["detected_official_links"]],["tnpsc"])
  self.assertNotIn("source_type",lead)

 def test_aggregator_post_without_official_link_is_not_publishable(self):
  post={"slug":"no-official-link","link":"https://tamilanguide.in/no-link/",
        "title":{"rendered":"Unverified job alert"},"content":{"rendered":"Apply soon"},"date":None}
  lead=module.parse_post(post,SOURCES,"2026-12-04T00:00:00+00:00")
  self.assertEqual(lead["detected_official_links"],[])
  self.assertEqual(lead["status"],"needs_review")
  self.assertTrue(lead["verification_note"])

if __name__=="__main__": unittest.main()
