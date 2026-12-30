import importlib.util, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("discovery_results",ROOT/"scripts/import_discovery_results.py")
m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
class DiscoveryResultTests(unittest.TestCase):
 def test_result_requires_official_link_and_stays_review_only(self):
  leads=[{"id":"tg-score","title":"TNUSRB SI Score Card","content_kind":"result","discovery_url":"https://tamilanguide.in/score/","detected_official_links":[{"url":"https://tnusrb.tn.gov.in/score.pdf"}]}]
  rows,n=m.build_candidates(leads,now="2026-12-28T00:00:00Z"); self.assertEqual(n,1)
  row=rows["discovery-result-tg-score"]; self.assertEqual(row["status"],"needs_review"); self.assertTrue(row["verification_required"])
 def test_missing_official_link_is_skipped(self):
  rows,n=m.build_candidates([{"id":"x","title":"Exam Result","content_kind":"result","detected_official_links":[]}]); self.assertEqual(rows,{}); self.assertEqual(n,0)
 def test_existing_review_decision_is_preserved(self):
  lead={"id":"tg-r","title":"Exam Result","content_kind":"result","detected_official_links":[{"url":"https://exam.gov.in/result"}]}
  old={"discovery-result-tg-r":{"id":"discovery-result-tg-r","status":"rejected","first_detected_at":"2026-01-01"}}
  rows,_=m.build_candidates([lead],old); self.assertEqual(rows["discovery-result-tg-r"]["status"],"rejected"); self.assertEqual(rows["discovery-result-tg-r"]["first_detected_at"],"2026-01-01")
 def test_classifies_admit_cards_answer_keys_and_merit_lists(self):
  leads=[
   {"id":"a","title":"TNPSC Group 4 Hall Ticket","detected_official_links":[{"url":"https://tnpsc.gov.in/ht.pdf"}]},
   {"id":"b","title":"SSC CGL Provisional Answer Key","detected_official_links":[{"url":"https://ssc.gov.in/ak.pdf"}]},
   {"id":"c","title":"Final Merit List 2026","detected_official_links":[{"url":"https://upsc.gov.in/ml.pdf"}]},
  ]
  rows,n=m.build_candidates(leads,now="2026-12-28T00:00:00Z")
  self.assertEqual(n,3)
  self.assertEqual(rows["discovery-result-a"]["result_type"],"admit_card")
  self.assertEqual(rows["discovery-result-b"]["result_type"],"answer_key")
  self.assertEqual(rows["discovery-result-c"]["result_type"],"merit_list")
if __name__=="__main__": unittest.main()