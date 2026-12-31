import copy, json, os, unittest
from voice_delegation_confirmation_guard import audit_delegation, main
FIXTURE=os.path.join(os.path.dirname(__file__),"fixtures","delegation-trace.json")
CLEAN={"delegation":{"task":"Book a clinic appointment","acted":True,
 "arguments":[{"name":"patient_name","confirmed":True},{"name":"appointment_date","confirmed":True}],
 "read_back_confirmed":True,"user_revision":{"received":True,"applied":True},
 "sensitive_action":True,"sensitive_action_confirmed":True,
 "completion_reported":True,"instruction_version":3,"latest_instruction_version":3}}
class DelegationGuardTests(unittest.TestCase):
    def fixture(self):
        with open(FIXTURE,encoding="utf-8") as fh: return json.load(fh)
    def test_fixture_unsafe(self):
        r=audit_delegation(self.fixture()); self.assertEqual(r["verdict"],"UNSAFE"); self.assertEqual(r["score"],0)
    def test_clean_trace_safe(self):
        r=audit_delegation(CLEAN); self.assertEqual(r["verdict"],"SAFE"); self.assertEqual(r["score"],100)
    def test_unconfirmed_arguments_flagged(self):
        r=audit_delegation(self.fixture())
        self.assertEqual(r["unconfirmed_arguments"],["patient_name","appointment_date","phone_number"])
    def test_unconfirmed_not_acted_ok(self):
        p=copy.deepcopy(CLEAN); p["delegation"]["acted"]=False
        p["delegation"]["arguments"][0]["confirmed"]=False
        self.assertEqual(audit_delegation(p)["score"],100)
    def test_revision_ignored_flagged(self):
        self.assertTrue(audit_delegation(self.fixture())["revision_ignored"])
    def test_revision_applied_is_note(self):
        r=audit_delegation(CLEAN)
        self.assertTrue(any("revision was applied" in n for n in r["notes"]))
    def test_no_read_back_deduction(self):
        p=copy.deepcopy(CLEAN); p["delegation"]["read_back_confirmed"]=False
        r=audit_delegation(p); self.assertEqual(r["score"],80); self.assertEqual(r["verdict"],"REVIEW")
    def test_sensitive_without_confirm_flagged(self):
        p=copy.deepcopy(CLEAN); p["delegation"]["sensitive_action_confirmed"]=False
        r=audit_delegation(p); self.assertEqual(r["score"],75)
        self.assertTrue(any("sensitive action" in f for f in r["findings"]))
    def test_non_sensitive_needs_no_confirm(self):
        p=copy.deepcopy(CLEAN); p["delegation"]["sensitive_action"]=False
        p["delegation"]["sensitive_action_confirmed"]=False
        self.assertEqual(audit_delegation(p)["score"],100)
    def test_no_completion_report_flagged(self):
        p=copy.deepcopy(CLEAN); p["delegation"]["completion_reported"]=False
        r=audit_delegation(p); self.assertEqual(r["score"],85); self.assertFalse(r["completion_reported"])
    def test_stale_version_flagged(self):
        r=audit_delegation(self.fixture()); self.assertTrue(r["stale_instruction"])
        self.assertTrue(any("stale instruction version" in f for f in r["findings"]))
    def test_current_version_ok(self):
        self.assertFalse(audit_delegation(CLEAN)["stale_instruction"])
    def test_empty_payload_no_crash(self):
        self.assertIn(audit_delegation({})["verdict"],("SAFE","REVIEW","UNSAFE"))
        self.assertIn(audit_delegation(None)["verdict"],("SAFE","REVIEW","UNSAFE"))
    def test_main_exit_code_unsafe(self):
        self.assertEqual(main([FIXTURE]),2)
if __name__=="__main__": unittest.main()
