import importlib.util
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("ai_extract_job", ROOT / "scripts/ai_extract_job.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class AiExtractJobTests(unittest.TestCase):
    def setUp(self):
        self.sources = [{
            "id": "tnpsc", "name": "TNPSC", "enabled": True,
            "source_type": "official_portal",
            "domain_allowlist": ["tnpsc.gov.in", "tnpscexams.in"]
        }]

    def test_identifies_source_from_official_domain(self):
        with patch.object(module, "safe_public_url", return_value=True):
            source, verified = module.identify_source("https://www.tnpsc.gov.in/notifications", self.sources)
        self.assertTrue(verified)
        self.assertEqual(source["id"], "tnpsc")

    def test_unregistered_domain_becomes_pending_candidate(self):
        with patch.object(module, "safe_public_url", return_value=True):
            candidate, verified = module.identify_source(
                "https://new-recruitment.example/notice", self.sources)
        self.assertFalse(verified)
        self.assertEqual(candidate["source_type"], "unverified_candidate")
        self.assertEqual(candidate["verification_status"], "pending")
        self.assertEqual(candidate["domain_allowlist"], ["new-recruitment.example"])

    def test_existing_pending_domain_can_be_reused_but_not_trusted(self):
        pending = [{
            "id": "pending-careers-example-org", "name": "careers.example.org",
            "source_type": "unverified_candidate", "domain_allowlist": ["careers.example.org"]
        }]
        with patch.object(module, "safe_public_url", return_value=True):
            candidate, verified = module.identify_source(
                "https://careers.example.org/jobs", self.sources, pending_sources=pending)
        self.assertFalse(verified)
        self.assertEqual(candidate["id"], "pending-careers-example-org")

    def test_pending_registry_records_new_urls_without_trusting_them(self):
        pending = {"schema_version": "1.0.0", "sources": []}
        candidate = {
            "id": "pending-careers-example-org", "domain_allowlist": ["careers.example.org"],
            "submitted_urls": ["https://careers.example.org/notice"], "submission_count": 1,
            "verification_status": "pending", "source_type": "unverified_candidate"
        }
        module.update_pending_registry(candidate, pending, "https://careers.example.org/notice")
        module.update_pending_registry(candidate, pending, "https://careers.example.org/notice-2")
        self.assertEqual(len(pending["sources"]), 1)
        self.assertEqual(pending["sources"][0]["submission_count"], 2)
        self.assertEqual(pending["sources"][0]["verification_status"], "pending")

    def test_rejects_wrong_explicit_source(self):
        with patch.object(module, "safe_public_url", return_value=True):
            with self.assertRaisesRegex(ValueError, "does not match"):
                module.identify_source("https://upsc.gov.in/notice", self.sources, "tnpsc")

    def test_rejects_http_and_local_addresses(self):
        self.assertFalse(module.safe_public_url("http://www.tnpsc.gov.in/"))
        self.assertFalse(module.safe_public_url("https://127.0.0.1/"))
        self.assertFalse(module.safe_public_url("https://localhost/"))

    def test_host_allowlist_uses_domain_boundary(self):
        self.assertTrue(module.host_matches("jobs.tnpsc.gov.in", ["tnpsc.gov.in"]))
        self.assertFalse(module.host_matches("tnpsc.gov.in.fake.example", ["tnpsc.gov.in"]))

    def test_shared_domains_require_source_id(self):
        shared = self.sources + [{
            "id": "tnpsc-press-releases", "name": "TNPSC Press Releases", "enabled": True,
            "source_type": "official_portal", "domain_allowlist": ["tnpsc.gov.in"]
        }]
        with patch.object(module, "safe_public_url", return_value=True):
            with self.assertRaisesRegex(ValueError, "Supply source_id"):
                module.identify_source("https://www.tnpsc.gov.in/English/Notification1.aspx", shared)
            source, verified = module.identify_source(
                "https://www.tnpsc.gov.in/English/Notification1.aspx", shared, "tnpsc")
        self.assertTrue(verified)
        self.assertEqual(source["id"], "tnpsc")

    def test_source_id_is_case_insensitive(self):
        with patch.object(module, "safe_public_url", return_value=True):
            source, verified = module.identify_source(
                "https://www.tnpsc.gov.in/notifications", self.sources, "TNPSC")
        self.assertTrue(verified)
        self.assertEqual(source["id"], "tnpsc")

    def test_pending_registry_rejects_invalid_json_with_clear_error(self):
        import tempfile
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "pending-sources.json"
            path.write_text('{"sources": []}\\n', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Invalid JSON in"):
                module.load_pending_registry(path)

    def test_pending_registry_loads_valid_json(self):
        import tempfile, json
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "pending-sources.json"
            path.write_text(json.dumps({"schema_version": "1.0.0", "sources": []}), encoding="utf-8")
            self.assertEqual(module.load_pending_registry(path)["sources"], [])

    def test_local_pdf_is_read_without_network_fetch(self):
        import tempfile
        with tempfile.TemporaryDirectory(dir=module.ROOT) as directory:
            root = Path(directory)
            (root / "notice.pdf").write_bytes(b"%PDF-test-content")
            relative = (root / "notice.pdf").relative_to(module.ROOT)
            with patch.object(module, "pdf_text", return_value="Official vacancy notification text"):
                documents, material = module.extract_local_pdf(str(relative), "https://careers.bhel.in/et_st_2027/ET%20Detailed%20AD%202026.pdf")
            self.assertEqual(documents[0]["kind"], "pdf")
            self.assertIn("Official vacancy notification text", material)
            self.assertTrue(documents[0]["sha256"])

    def test_local_pdf_rejects_path_outside_repository(self):
        with self.assertRaisesRegex(ValueError, "inside the checked-out repository"):
            module.extract_local_pdf("../outside.pdf", "https://careers.bhel.in/notice.pdf")


    def test_deterministic_validation_derives_bhel_notice_and_blocks_missing_dates(self):
        material = (
            "[PDF page 1]\\nAdvt. 02/2026\\n"
            "Recruitment of 200* Engineer/Executive Trainees as per break up below:\\n"
            "[PDF page 7]\\nThe submission of applications will be ONLINE only through our website https://careers.bhel.in."
        )
        source = {"name":"Bharat Heavy Electricals Limited","domain_allowlist":["careers.bhel.in"]}
        extracted = {
            "content_type":"vacancy","organization":"BHEL",
            "post_title":"Engineer/Executive Trainee - 2027 Recruitment",
            "notification_number":None,"vacancies":103379,"qualification":"Unsupported qualification",
            "age_limit":"27-29 years","application_start":None,"application_end":None,
            "selection_process":"Unsupported selection","location":None,
            "official_notification_url":"https://careers.bhel.in/notice.pdf",
            "application_url":"https://careers.bhel.in/notice.pdf","summary":"Draft",
            "confidence":100,"field_evidence":[
                {"field":"RECRUITMENT OF ENGINEER/EXECUTIVE TRAINEES",
                 "value":"Recruitment of 200* Engineer/Executive Trainees as per break up below:",
                 "source_url":"https://careers.bhel.in/notice.pdf","pdf_page":1}
            ],"uncertainties":[]
        }
        documents=[{"kind":"pdf","final_url":"https://careers.bhel.in/notice.pdf"}]
        evidence, blockers = module.validate_extraction(
            extracted, material, documents, source, True, "https://careers.bhel.in/notice.pdf")
        self.assertEqual(extracted["notification_number"],"02/2026")
        self.assertEqual(extracted["vacancies"],200)
        self.assertIsNone(extracted["application_url"])
        self.assertTrue(any("application destination" in x for x in blockers))
        self.assertIsNone(extracted["age_limit"])
        self.assertIsNone(extracted["application_end"])
        self.assertTrue(any("closing date" in x for x in blockers))
        self.assertLessEqual(extracted["confidence"],90)
        self.assertTrue(any(x["field"]=="vacancies" for x in evidence))

    def test_bhel_last_page_dates_and_selection_are_extracted(self):
        selection_excerpt = (
            "Candidates interested in joining BHEL as Engineer/Executive Trainee will have to "
            "appear for a Computer Based Examination (CBE). Based on the CBE Marks and requirement, "
            "candidates will be shortlisted for Interview in order of merit in ratio of 1:5 to the "
            "number of vacancies in each discipline and Category. The final merit list shall be "
            "prepared on the basis of 75% weightage to Computer Based Examination Score & "
            "25% weightage to Interview Score."
        )
        material = (
            "[PDF page 1]\\nAdvt. 02/2026\\nBHARAT HEAVY ELECTRICALS LIMITED\\n"
            "Engineer/Executive Trainee recruitment\\nRecruitment of 200 Engineer/Executive Trainees\\n"
            "[PDF page 4]\\nSELECTION PROCESS\\n" + selection_excerpt + "\\n"
            "[PDF page 7]\\nDIARY DATES\\n"
            "Opening of On-line submission of application 25ᵗʰ November, 2026 at 10:00 AM\\n"
            "Closing of On-line submission of application 28ᵗʰ December, 2026 at 11:45 PM\\n"
            "The submission of applications will be ONLINE only through our website "
            "https://careers.bhel.in."
        )
        extracted = {
            "content_type":"vacancy","organization":"BHEL",
            "post_title":"Engineer/Executive Trainee - 2027 Recruitment",
            "notification_number":"02/2026","vacancies":200,
            "qualification":None,"age_limit":None,"application_start":None,
            "application_end":None,"selection_process":None,"location":None,
            "official_notification_url":"https://careers.bhel.in/notice.pdf",
            "application_url":None,"application_portal_url":None,
            "summary":"Draft","confidence":50,
            "field_evidence":[{"field":"SELECTION PROCESS","value":selection_excerpt,
                               "source_url":"https://careers.bhel.in/notice.pdf","pdf_page":4}],
            "uncertainties":[]
        }
        docs=[{"kind":"pdf","final_url":"https://careers.bhel.in/notice.pdf"}]
        evidence, blockers = module.validate_extraction(
            extracted, material, docs,
            {"name":"Bharat Heavy Electricals Limited","domain_allowlist":["careers.bhel.in"]},
            True, "https://careers.bhel.in/notice.pdf")
        self.assertEqual(extracted["application_start"],"2026-11-25")
        self.assertEqual(extracted["application_end"],"2026-12-28")
        self.assertIn("Computer Based Examination",extracted["selection_process"])
        self.assertIn("75%",extracted["selection_process"])
        self.assertEqual(extracted["application_portal_url"],"https://careers.bhel.in/")
        self.assertIsNone(extracted["application_url"])
        self.assertTrue(any(x["field"]=="application_start" and x["pdf_page"]==7 for x in evidence))
        self.assertTrue(any(x["field"]=="application_end" and x["pdf_page"]==7 for x in evidence))
        self.assertFalse(any("closing date" in x for x in blockers))

    def test_local_pdf_keeps_last_page_when_long_document_is_truncated(self):
        import tempfile
        with tempfile.TemporaryDirectory(dir=module.ROOT) as directory:
            root = Path(directory)
            (root / "notice.pdf").write_bytes(b"%PDF-test-content")
            relative = (root / "notice.pdf").relative_to(module.ROOT)
            long_text = ("[PDF page 1]\\n" + ("opening content " * 1700)
                         + "\\n[PDF page 6]\\n" + ("middle content " * 500)
                         + "\\n[PDF page 7]\\nClosing of On-line submission of application "
                         "28th December, 2026")
            with patch.object(module, "pdf_text", return_value=long_text):
                documents, material = module.extract_local_pdf(str(relative), "https://careers.bhel.in/notice.pdf")
            self.assertIn("[PDF page 1]",material)
            self.assertIn("[PDF page 7]",material)
            self.assertIn("28th December, 2026",material)
            self.assertLessEqual(len(material),module.MAX_TEXT)

    def test_bhel_it_cs_table_extracts_discipline_specific_qualification_age_and_location(self):
        # Mirror the actual PDF layout: vacancy breakup on page 1, job specifications
        # on page 2, and equivalent IT/CS qualifications on page 3.
        material = (
            "[PDF page 1]\nAdvt. 02/2026\nBHARAT HEAVY ELECTRICALS LIMITED\n"
            "ENGINEER/EXECUTIVE TRAINEE- 2027 RECRUITMENT\n"
            "Recruitment of 200* Engineer/Executive Trainees as per break up below:\n"
            "IT/CS 4 1 3 1 1 10 - Delhi\n"
            "[PDF page 2]\nJOB SPECIFICATIONS\n"
            "Engineer Trainee in (Mechanical/Electrical/Electronics/Civil/ IT or CS)\n"
            "Full-Time Bachelor’s Degree in Engineering /Technology or Five-year integrated "
            "Master’s degree or Dual Degree programme in Engineering or Technology in the "
            "disciplines of Mechanical or Electrical or Electronics or Civil or IT/CS "
            "Engineering from a recognized Indian University/ Institute*\n"
            "27 Years (Candidates born before 01/11/1999 are not eligible to apply)\n"
            "29 Years for candidates having two years’ full time Post Graduation in Engineering "
            "or Business Administration/Management\n"
            "[PDF page 3]\nEquivalent Qualifications in Mechanical/Electrical/Electronics/Civil/ IT or CS\n"
            "IT /CS (Candidates having qualification in the equivalent Engineering as listed may "
            "appear for Examination for IT/CS)\n1. Information Technology\n"
            "2. Computer Science and Engineering\n3. Software Engineering\n"
            "4. Artificial Intelligence and Machine Learning\n"
            "5. Artificial Intelligence (AI) and Data Science"
        )
        extracted = {"content_type":"vacancy","organization":None,"post_title":"Engineer/Executive Trainee- 2027 Recruitment",
            "notification_number":None,"vacancies":None,"qualification":None,"age_limit":None,
            "application_start":None,"application_end":None,"selection_process":None,"location":None,
            "official_notification_url":None,"application_url":None,"summary":"Draft",
            "confidence":0,"field_evidence":[],"uncertainties":[]}
        docs=[{"kind":"pdf","final_url":"https://careers.bhel.in/notice.pdf"}]
        evidence, blockers = module.validate_extraction(
            extracted, material, docs,
            {"name":"Bharat Heavy Electricals Limited","domain_allowlist":["careers.bhel.in"]},
            True, "https://careers.bhel.in/notice.pdf")
        self.assertEqual(extracted["vacancies"],200)
        self.assertEqual(extracted["notification_number"],"02/2026")
        self.assertIn("27 years",extracted["age_limit"])
        self.assertIn("29 years",extracted["age_limit"])
        self.assertIn("Bachelor's degree",extracted["qualification"])
        self.assertIn("Software Engineering",extracted["qualification"])
        self.assertEqual(extracted["location"],"Delhi")
        self.assertEqual(extracted["discipline_vacancies"],{"IT/CS":10})
        self.assertTrue(any(x["field"]=="qualification" and x["pdf_page"]==2 for x in evidence))
        self.assertTrue(any(x["field"]=="qualification" and x["pdf_page"]==3 for x in evidence))
        self.assertTrue(any(x["field"]=="age_limit" and x["pdf_page"]==2 for x in evidence))
        self.assertTrue(any(x["field"]=="location" and x["pdf_page"]==1 for x in evidence))

    def test_form_or_url_identifier_is_never_a_vacancy_count(self):
        material = "https://example.gov.in/forms/103379/Index.html\\nRegistration ID 103379"
        extracted = {"content_type":"vacancy","vacancies":103379,"field_evidence":[]}
        docs=[]
        evidence, blockers = module.validate_extraction(
            extracted, material, docs,
            {"name":"Example","domain_allowlist":["example.gov.in"]}, True,
            "https://example.gov.in/forms/103379/Index.html")
        self.assertIsNone(extracted["vacancies"])
        self.assertTrue(any("Vacancy count" in x for x in blockers))

    def test_pdf_is_never_accepted_as_application_destination(self):
        material = "General footer: Apply online at https://careers.example.gov.in/apply"
        extracted = {"content_type":"vacancy","field_evidence":[],"application_url":"https://careers.example.gov.in/notice.pdf"}
        docs=[]
        evidence, blockers = module.validate_extraction(
            extracted, material, docs,
            {"name":"Example","domain_allowlist":["careers.example.gov.in"]}, True,
            "https://careers.example.gov.in/notice.pdf")
        self.assertIsNone(extracted["application_url"])


    def test_bank_of_baroda_summary_fields_are_extracted_from_official_page(self):
        material = (
            "RECRUITMENT OF PROFESSIONALS ON REGULAR BASIS IN VARIOUS DEPARTMENTS: "
            "BOB/HRM/REC/ADVT/2026/22\nLocation: Pan India\nVacancies: 105\n"
            "Last Date to apply: 28 Dec 2026\n"
            "[PDF page 1]\nOnline Registration of Application starts from: 08.12.2026 "
            "Last date for Submission of Application & Payment of fees: 28.12.2026"
        )
        extracted = {"content_type":"vacancy","organization":"Bank of Baroda",
            "post_title":"Recruitment of Professionals on Regular Basis in Various Departments",
            "notification_number":"No","vacancies":None,"qualification":None,"age_limit":None,
            "application_start":None,"application_end":None,"selection_process":None,
            "location":None,"official_notification_url":None,"application_url":None,
            "summary":"Draft","confidence":90,"field_evidence":[],"uncertainties":[]}
        source = {"name":"Bank of Baroda – Careers","domain_allowlist":["bankofbaroda.bank.in"]}
        docs = [{"kind":"html","final_url":"https://bankofbaroda.bank.in/career/current-opportunities/example"},
                {"kind":"pdf","final_url":"https://bankofbaroda.bank.in/career/notice.pdf"}]
        evidence, blockers = module.validate_extraction(extracted, material, docs, source, True,
            "https://bankofbaroda.bank.in/career/current-opportunities/example")
        self.assertEqual(extracted["notification_number"],"BOB/HRM/REC/ADVT/2026/22")
        self.assertEqual(extracted["vacancies"],105)
        self.assertEqual(extracted["application_start"],"2026-12-08")
        self.assertEqual(extracted["application_end"],"2026-12-28")
        self.assertEqual(extracted["location"],"Pan India")
        self.assertIsNone(extracted["application_url"])
        self.assertEqual(extracted["official_notification_url"],"https://bankofbaroda.bank.in/career/notice.pdf")
        self.assertTrue(any("application destination" in x for x in blockers))
        self.assertTrue(any(x["field"]=="application_start" for x in evidence))
        self.assertTrue(any(x["field"]=="application_end" for x in evidence))

    def test_bank_of_baroda_pdf_is_selected_as_official_notification(self):
        extracted = {"content_type":"vacancy","field_evidence":[],"notification_number":None,
                     "vacancies":None,"application_url":None,"application_end":None,
                     "official_notification_url":None}
        material = "Vacancies: 105"
        docs = [{"kind":"html","final_url":"https://bankofbaroda.bank.in/career/example"},
                {"kind":"pdf","final_url":"https://bankofbaroda.bank.in/career/notice.pdf"}]
        module.validate_extraction(extracted, material, docs,
            {"domain_allowlist":["bankofbaroda.bank.in"]}, True,
            "https://bankofbaroda.bank.in/career/example")
        self.assertEqual(extracted["official_notification_url"],"https://bankofbaroda.bank.in/career/notice.pdf")


    def test_unrelated_external_apply_link_is_rejected(self):
        material = (
            "OFFICIAL LINK label=Apply Now context=Bank of Baroda personal banking product "
            "Apply Now URL=https://pmsuryaghar.gov.in/#/"
        )
        extracted = {"content_type":"vacancy","field_evidence":[],"application_url":"https://pmsuryaghar.gov.in/#/"}
        evidence, blockers = module.validate_extraction(extracted, material,
            [{"kind":"html","final_url":"https://bankofbaroda.bank.in/career/example"}],
            {"name":"Bank of Baroda","domain_allowlist":["bankofbaroda.bank.in"]}, True,
            "https://bankofbaroda.bank.in/career/example")
        self.assertIsNone(extracted["application_url"])
        self.assertTrue(any("application destination" in x for x in blockers))

    def test_recruitment_card_apply_link_is_accepted_from_contextual_anchor(self):
        material = (
            "OFFICIAL LINK label=Apply Now context=RECRUITMENT OF PROFESSIONALS "
            "BOB/HRM/REC/ADVT/2026/22 Vacancies 105 Last Date to apply 28 Dec 2026 "
            "URL=https://ibpsonline.ibps.in/bobdec26/"
        )
        extracted = {"content_type":"vacancy","field_evidence":[],"application_url":None}
        module.validate_extraction(extracted, material,
            [{"kind":"html","final_url":"https://bankofbaroda.bank.in/career/example"}],
            {"name":"Bank of Baroda","domain_allowlist":["bankofbaroda.bank.in"]}, True,
            "https://bankofbaroda.bank.in/career/example")
        self.assertEqual(extracted["application_url"],"https://ibpsonline.ibps.in/bobdec26/")


    def test_bob_post_specific_eligibility_and_selection_are_extracted(self):
        page_one = (
            "Manager – AI Engineer MMG/S-II 103 Min.: 23 Max.: 33 "
            "Full-time B.E. / B.Tech. / M.Tech. / M.E. in Computer Science / Information Technology "
            "Associate Member of Institute of Company Secretaries of India (ACS-ICSI) "
            "Minimum -03- years of work experience "
            "Minimum -2- Years of Experience Minimum -3- Years of Experience "
            "Company Secretariat JMG/S-I 1 Min.: 24 Max.: 36 "
            "MMG/S-II 1 Min.: 25 Max.: 37"
        )
        page_four = (
            "The selection process may comprise Application Scrutiny, Online Test, "
            "Psychometric Test or any other test deemed suitable for further selection "
            "process followed by Group Discussion and/or Interview / Multiple rounds of Interviews"
        )
        material = ("[PDF page 1]\n" + page_one + "\n[PDF page 4]\n" + page_four +
                    "\nBOB/HRM/REC/ADVT/2026/22")
        extracted = {"content_type":"vacancy","field_evidence":[],"notification_number":None,
                     "vacancies":None,"qualification":None,"age_limit":None,
                     "application_start":None,"application_end":None,"selection_process":None,
                     "location":None,"official_notification_url":None,"application_url":None,
                     "confidence":0}
        docs=[{"kind":"pdf","final_url":"https://bankofbaroda.bank.in/career/notice.pdf"}]
        evidence, blockers = module.validate_extraction(extracted,material,docs,
            {"name":"Bank of Baroda","domain_allowlist":["bankofbaroda.bank.in"]},True,
            "https://bankofbaroda.bank.in/career/notice.pdf")
        self.assertIn("23–33 years",extracted["age_limit"])
        self.assertIn("24–36 years",extracted["age_limit"])
        self.assertIn("25–37 years",extracted["age_limit"])
        self.assertIn("ACS-ICSI",extracted["qualification"])
        self.assertIn("Application scrutiny",extracted["selection_process"])
        self.assertTrue(any(x["field"]=="qualification" for x in evidence))
        self.assertTrue(any(x["field"]=="age_limit" for x in evidence))
        self.assertTrue(any(x["field"]=="selection_process" for x in evidence))


    def test_bhel_dates_selection_and_portal_are_extracted_separately(self):
        material = (
            "[PDF page 1]\nAdvt. 02/2026\nBHARAT HEAVY ELECTRICALS LIMITED\n"
            "ENGINEER/EXECUTIVE TRAINEE- 2027 RECRUITMENT\n"
            "Recruitment of 200 Engineer/Executive Trainees\nIT/CS 4 1 3 1 1 10 - Delhi\n"
            "[PDF page 5]\nBHEL SELECTION PROCESS (For Engineer/Executive Trainees):\n"
            "Candidates interested in joining BHEL as Engineer/Executive Trainee will have to appear for a "
            "Computer Based Examination (CBE). Based on the CBE Marks and requirement, candidates will be "
            "shortlisted for Interview in order of merit in ratio of 1:5 to the number of vacancies in each "
            "discipline and Category. The final merit list shall be prepared on the basis of 75% weightage to "
            "Computer Based Examination Score and 25% weightage to Interview Score.\n"
            "[PDF page 7]\nThe submission of applications will be ONLINE only through our website "
            "https://careers.bhel.in.\nDIARY DATES: Opening of On-line submission of application "
            "25th November, 2026 at 10:00 AM. Closing of On-line submission of application "
            "28th December, 2026 at 11:45 PM."
        )
        extracted = {
            "content_type":"vacancy","organization":"Bharat Heavy Electricals Limited",
            "post_title":"Engineer/Executive Trainee - 2027 Recruitment","notification_number":None,
            "vacancies":None,"qualification":None,"age_limit":None,"application_start":None,
            "application_end":None,"selection_process":None,"location":None,
            "official_notification_url":None,"application_url":None,"application_portal_url":None,
            "summary":"Draft","confidence":0,"field_evidence":[],"uncertainties":[]
        }
        docs=[{"kind":"pdf","final_url":"https://careers.bhel.in/et_st_2027/ET%20Detailed%20AD%202026.pdf"}]
        evidence, blockers = module.validate_extraction(
            extracted, material, docs,
            {"name":"Bharat Heavy Electricals Limited","domain_allowlist":["careers.bhel.in"]},
            True, docs[0]["final_url"])
        self.assertEqual(extracted["application_start"],"2026-11-25")
        self.assertEqual(extracted["application_end"],"2026-12-28")
        self.assertIn("Computer Based Examination",extracted["selection_process"])
        self.assertIn("75%",extracted["selection_process"])
        self.assertEqual(extracted["application_portal_url"],"https://careers.bhel.in/")
        self.assertIsNone(extracted["application_url"])
        self.assertTrue(any(x["field"]=="application_start" and x["pdf_page"]==7 for x in evidence))
        self.assertTrue(any(x["field"]=="application_end" and x["pdf_page"]==7 for x in evidence))
        self.assertTrue(any(x["field"]=="selection_process" and x["pdf_page"]==5 for x in evidence))
        self.assertTrue(any("application destination" in x for x in blockers))


    def test_bhel_selection_uses_exact_model_evidence_when_page_regex_differs(self):
        quote = (
            "BHEL SELECTION PROCESS: Engineer/Executive Trainee candidates sit for a Computer Based "
            "Examination (CBE), shortlisted candidates are invited to Interview; final merit "
            "carries 75% weightage to Computer Based Examination Score and 25% weightage to Interview Score."
        )
        material = (
            "[PDF page 1]\\nAdvt. 02/2026\\nBHARAT HEAVY ELECTRICALS LIMITED\\n"
            "ENGINEER/EXECUTIVE TRAINEE- 2027 RECRUITMENT\\n"
            "[PDF page 5]\\n" + quote
        )
        extracted = {
            "content_type":"vacancy","organization":"Bharat Heavy Electricals Limited",
            "post_title":"Engineer/Executive Trainee - 2027 Recruitment","notification_number":None,
            "vacancies":None,"qualification":None,"age_limit":None,"application_start":None,
            "application_end":None,"selection_process":"Computer Based Examination (CBE) followed by Interview",
            "location":None,"official_notification_url":None,"application_url":None,
            "application_portal_url":None,"summary":"Draft","confidence":0,
            "field_evidence":[{"field":"SELECTION PROCESS","value":quote,"source_url":"https://careers.bhel.in/notice.pdf","pdf_page":5}],
            "uncertainties":[]
        }
        docs=[{"kind":"pdf","final_url":"https://careers.bhel.in/notice.pdf"}]
        module.validate_extraction(
            extracted, material, docs,
            {"name":"Bharat Heavy Electricals Limited","domain_allowlist":["careers.bhel.in"]},
            True, docs[0]["final_url"])
        self.assertIn("75%",extracted["selection_process"])
        self.assertIn("25%",extracted["selection_process"])

if __name__ == "__main__":
    unittest.main()
