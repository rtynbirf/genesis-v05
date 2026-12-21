import importlib.util
import sys
import unittest
from pathlib import Path
MODULE_PATH=Path(__file__).with_name("item_029_change_log.py")
SPEC=importlib.util.spec_from_file_location("item029",MODULE_PATH)
MODULE=importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name]=MODULE
SPEC.loader.exec_module(MODULE)


def event(eid,seq,**overrides):
    d={"event_id":eid,"sequence":seq,"event_type":"decision","subject_type":"asset",
      "subject_id":"ASSET-001","summary":f"Decision {seq}","rationale":"Documented production rationale",
      "actor_id":"producer-01","occurred_at":f"2027-01-0{seq}T12:00:00Z",
      "impact_areas":["quality","schedule"],"state":"recorded",
      "causal_parent_ids":[],"supersedes_event_id":None,"evidence":[f"event:{seq}:evidence"]}
    d.update(overrides); return d


def brief(**overrides):
    d={"project_id":"GENESIS-PILOT-001","change_log_reviewed":True,
      "team_member_ids":["producer-01","director-01"],
      "events":[event("EV-001",1),event("EV-002",2,causal_parent_ids=["EV-001"])]}
    d.update(overrides); return d


class ChangeLedgerTests(unittest.TestCase):
    def test_complete_ledger_compiles(self):
        r=MODULE.compile_change_ledger(brief())
        self.assertEqual(r["status"],"READY_FOR_APPROVAL")
        self.assertEqual(r["event_count"],2)
        self.assertEqual(r["events"][1]["previous_event_hash"],r["events"][0]["event_hash"])

    def test_empty_ledger_blocks(self):
        self.assertEqual(MODULE.compile_change_ledger(brief(events=[]))["status"],"NEEDS_INPUT")

    def test_unreviewed_ledger_blocks(self):
        self.assertEqual(MODULE.compile_change_ledger(brief(change_log_reviewed=False))["status"],"NEEDS_INPUT")

    def test_duplicate_event_id_rejected(self):
        with self.assertRaises(ValueError): MODULE.compile_change_ledger(brief(events=[event("EV-001",1),event("EV-001",2)]))

    def test_duplicate_sequence_rejected(self):
        with self.assertRaises(ValueError): MODULE.compile_change_ledger(brief(events=[event("EV-001",1),event("EV-002",1)]))

    def test_sequence_gap_rejected(self):
        with self.assertRaises(ValueError): MODULE.compile_change_ledger(brief(events=[event("EV-001",1),event("EV-002",3)]))

    def test_boolean_sequence_rejected(self):
        with self.assertRaises(ValueError): MODULE.compile_change_ledger(brief(events=[event("EV-001",True)]))

    def test_unknown_actor_rejected(self):
        with self.assertRaises(ValueError): MODULE.compile_change_ledger(brief(events=[event("EV-001",1,actor_id="ghost")]))

    def test_unknown_causal_parent_rejected(self):
        with self.assertRaises(ValueError): MODULE.compile_change_ledger(brief(events=[event("EV-001",1,causal_parent_ids=["MISSING"])]))

    def test_future_causal_parent_rejected(self):
        with self.assertRaises(ValueError): MODULE.compile_change_ledger(brief(events=[event("EV-001",1,causal_parent_ids=["EV-002"]),event("EV-002",2)]))

    def test_unknown_superseded_event_rejected(self):
        with self.assertRaises(ValueError): MODULE.compile_change_ledger(brief(events=[event("EV-001",1,supersedes_event_id="MISSING")]))

    def test_invalid_impact_area_rejected(self):
        with self.assertRaises(ValueError):
            MODULE.compile_change_ledger(brief(events=[event("EV-001",1,impact_areas=["telepathy"])]))

    def test_supersedes_must_target_same_subject(self):
        first=event("EV-001",1,subject_id="ASSET-A")
        second=event("EV-002",2,subject_id="ASSET-B",supersedes_event_id="EV-001")
        with self.assertRaises(ValueError):
            MODULE.compile_change_ledger(brief(events=[first,second]))

    def test_approved_state_requires_attestation(self):
        with self.assertRaises(ValueError): MODULE.compile_change_ledger(brief(events=[event("EV-001",1,state="approved")]))

    def test_approved_state_with_attestation(self):
        e=event("EV-001",1,state="approved",approved_by="director-01",approved_at="2027-01-02T12:00:00Z")
        self.assertEqual(MODULE.compile_change_ledger(brief(events=[e]))["state_counts"]["approved"],1)

    def test_missing_evidence_blocks(self):
        r=MODULE.compile_change_ledger(brief(events=[event("EV-001",1,evidence=[])]))
        self.assertEqual(r["status"],"NEEDS_INPUT")

    def test_invalid_timestamp_rejected(self):
        with self.assertRaises(ValueError): MODULE.compile_change_ledger(brief(events=[event("EV-001",1,occurred_at="tomorrow")]))

    def test_invalid_event_type_rejected(self):
        with self.assertRaises(ValueError): MODULE.compile_change_ledger(brief(events=[event("EV-001",1,event_type="teleport")]))

    def test_order_independent_input_hash(self):
        d=brief(); first=MODULE.compile_change_ledger(d)
        d["events"].reverse(); second=MODULE.compile_change_ledger(d)
        self.assertEqual(first["ledger_sha256"],second["ledger_sha256"])

    def test_content_change_changes_head_hash(self):
        first=MODULE.compile_change_ledger(brief())
        d=brief(); d["events"][0]["summary"]="Changed decision"
        second=MODULE.compile_change_ledger(d)
        self.assertNotEqual(first["ledger_head_hash"],second["ledger_head_hash"])

    def test_approval_locks_ledger(self):
        d=brief(decision={"status":"APPROVED","approved_by":"director-01","approved_at":"2027-01-10T12:00:00Z"})
        self.assertEqual(MODULE.compile_change_ledger(d)["status"],"LOCKED")

    def test_incomplete_ledger_cannot_be_locked(self):
        d=brief(events=[],decision={"status":"APPROVED","approved_by":"director-01","approved_at":"2027-01-10T12:00:00Z"})
        self.assertEqual(MODULE.compile_change_ledger(d)["status"],"NEEDS_INPUT")


if __name__=="__main__": unittest.main()
