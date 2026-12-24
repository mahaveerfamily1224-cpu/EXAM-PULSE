import sys
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from validator import validate
from duplicate_checker import key

SOURCES={"tnpsc":{"id":"tnpsc","domain_allowlist":["tnpsc.gov.in"]}}
BASE={"id":"TNPSC-2026-001","organization":"TNPSC","post_title":"Group IV Services","region":"TN","category":"tamil-nadu","source_id":"tnpsc","official_notification_url":"https://www.tnpsc.gov.in/notification.pdf","status":"verified","notification_date":"2026-01-01","last_checked_at":"2026-01-02T00:00:00Z","verified_at":"2026-01-02T00:00:00Z","reviewed_by":"editor","source_type":"official","verification_checklist":True}

class DataEngineTests(unittest.TestCase):
    def test_complete_official_record_passes(self):
        self.assertEqual(validate(BASE,SOURCES),[])
    def test_external_notification_domain_is_rejected(self):
        record={**BASE,"official_notification_url":"https://fake-jobs.example/notice.pdf"}
        self.assertTrue(any("allowlist" in e for e in validate(record,SOURCES)))
    def test_automatic_record_does_not_require_human_reviewer(self):
        record={**BASE,"status":"auto_published","reviewed_by":"","verified_at":"","verification_checklist":False}
        self.assertEqual(validate(record,SOURCES),[])
    def test_boolean_is_not_a_vacancy_count(self):
        record={**BASE,"vacancies":True}
        self.assertTrue(any("vacancies" in e for e in validate(record,SOURCES)))
    def test_duplicate_key_uses_notification_number(self):
        a={"organization":"Tamil Nadu PSC","notification_number":"01/2026"}
        b={"organization":"Tamil Nadu PSC","notification_number":"01/2026","post_title":"Different title"}
        self.assertEqual(key(a),key(b))
if __name__=="__main__": unittest.main()
