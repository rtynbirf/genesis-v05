from __future__ import annotations

import ast
import copy
import hashlib
import json
import unittest
from pathlib import Path

from independent_witness_v01 import (
    VERIFIER_ID, canonical, digest, replay_rules, verify_run_document,
)


def make_version(version, rules, parent_hash, depth):
    body={"version":version,"rules":rules,"parent_hash":parent_hash}
    return {**body,"operator_hash":digest(body),"depth":depth}


def make_event(seq, kind, before_hash, after_hash, operator_hash, payload, previous):
    body={
        "seq":seq,"kind":kind,"before_hash":before_hash,"after_hash":after_hash,
        "operator_hash":operator_hash,"payload":payload,"previous_event_hash":previous,
    }
    return {**body,"event_hash":digest(body)}


def fixture():
    initial={"identity":"PID1","origin":["fixture"],"history":[],"data":{},"capabilities":[]}
    producer=[{"op":"set","key":"observations","value":["a","b","c"]}]
    counter=[{"op":"derive","key":"observation_count","value":"observations"}]
    child=producer+counter
    versions=[]
    v0=make_version(0,[],None,0); versions.append(v0)
    v1=make_version(1,producer,v0["operator_hash"],1); versions.append(v1)
    v2=make_version(2,counter,v1["operator_hash"],2); versions.append(v2)
    v3=make_version(3,child,v2["operator_hash"],3); versions.append(v3)
    final=replay_rules(child,initial)
    final["origin"].append("fixture-run")
    final["history"].append({"input":{"source":"fixture-run"},"operator_version":3})
    # replay_rules starts from the original case; the run state adds provenance before rules.
    final=replay_rules(child,{**initial,"origin":["fixture","fixture-run"],"history":[{"input":{"source":"fixture-run"},"operator_version":3}]})
    before_hash=digest(initial); after_hash=digest(final)
    events=[
        make_event(0,"OPERATOR_VERSION_CREATED",before_hash,before_hash,v0["operator_hash"],{"reason":"bootstrap"},None),
        make_event(1,"STATE_TRANSFORMED",before_hash,after_hash,v3["operator_hash"],{"input":{"source":"fixture-run"}},None),
    ]
    # Re-chain event 1 to event 0.
    events[1]=make_event(1,"STATE_TRANSFORMED",before_hash,after_hash,v3["operator_hash"],{"input":{"source":"fixture-run"}},events[0]["event_hash"])
    child_keys=["observation_count","observations"]
    parent_keys=[[],["observations"],[]]
    emergent=["observation_count"]
    return {
        "schema":"GENESIS-OPERATOR-GENESIS-0.5",
        "producer_id":"run_operator_genesis.py","commit":"a"*40,
        "operator_versions":versions,"event_ledger":events,"control_cases":[initial],
        "child_rules":child,"parent_rules":[[],producer,counter],
        "emergence_claim":{"emergent_keys":emergent,"born_from_version":3},
        "final_state":final,"final_state_sha256":digest(final),
        "final_operator_hash":v3["operator_hash"],
        "psi":{"child_keys":child_keys,"parent_keys":parent_keys,"emergent_keys":emergent,"emergent":True},
        "witness":{"novelty":{"verdict":"CONFIRMED"},"ledger":{"verdict":"CONFIRMED"}},
        "ledger_valid":True,"capabilities":final["capabilities"],"data_keys":len(final["data"]),
    }


class IndependentWitnessTests(unittest.TestCase):
    def setUp(self):
        self.document=fixture()
        self.raw=json.dumps(self.document,ensure_ascii=False,sort_keys=True).encode("utf-8")

    def verify(self,document=None,expected="a"*40):
        doc=self.document if document is None else document
        raw=json.dumps(doc,ensure_ascii=False,sort_keys=True).encode("utf-8")
        return verify_run_document(doc,raw,expected)

    def test_valid_artifact_is_confirmed(self):
        errors,report=self.verify()
        self.assertEqual(errors,[])
        self.assertEqual(report["verdict"],"CONFIRMED")
        self.assertTrue(report["independent"])
        self.assertEqual(report["verifier_id"],VERIFIER_ID)
        self.assertEqual(report["independent_replay"]["emergent_keys"],["observation_count"])

    def test_event_payload_tampering_is_detected(self):
        doc=copy.deepcopy(self.document); doc["event_ledger"][1]["payload"]["input"]["source"]="forged"
        errors,report=self.verify(doc)
        self.assertEqual(report["verdict"],"INVALID")
        self.assertTrue(any("event hash mismatch" in e for e in errors))

    def test_event_sequence_gap_is_detected(self):
        doc=copy.deepcopy(self.document); doc["event_ledger"][1]["seq"]=7
        errors,_=self.verify(doc)
        self.assertTrue(any("sequence number mismatch" in e for e in errors))

    def test_previous_event_hash_tampering_is_detected(self):
        doc=copy.deepcopy(self.document); doc["event_ledger"][1]["previous_event_hash"]="f"*64
        errors,_=self.verify(doc)
        self.assertTrue(any("previous event hash mismatch" in e for e in errors))

    def test_state_transition_discontinuity_is_detected_even_with_valid_event_hash(self):
        doc=copy.deepcopy(self.document)
        event=doc["event_ledger"][1]
        event["before_hash"]="f"*64
        body={k:event[k] for k in ("seq","kind","before_hash","after_hash","operator_hash","payload","previous_event_hash")}
        event["event_hash"]=digest(body)
        errors,_=self.verify(doc)
        self.assertTrue(any("state transition is discontinuous" in e for e in errors))

    def test_operator_hash_tampering_is_detected(self):
        doc=copy.deepcopy(self.document); doc["operator_versions"][2]["operator_hash"]="f"*64
        errors,_=self.verify(doc)
        self.assertTrue(any("operator_hash mismatch" in e for e in errors))

    def test_parent_lineage_tampering_is_detected(self):
        doc=copy.deepcopy(self.document); doc["operator_versions"][2]["parent_hash"]="f"*64
        errors,_=self.verify(doc)
        self.assertTrue(any("parent_hash does not match" in e for e in errors))

    def test_forged_emergent_claim_is_detected(self):
        doc=copy.deepcopy(self.document); doc["emergence_claim"]["emergent_keys"]=["observations"]
        errors,_=self.verify(doc)
        self.assertTrue(any("emergence_claim differs" in e for e in errors))

    def test_unreachable_child_rule_claim_is_detected(self):
        doc=copy.deepcopy(self.document); doc["child_rules"]=[{"op":"derive","key":"missing_count","value":"missing"}]
        errors,_=self.verify(doc)
        self.assertTrue(any("child_rules do not match" in e or "producer child_keys" in e for e in errors))

    def test_final_state_digest_tampering_is_detected(self):
        doc=copy.deepcopy(self.document); doc["final_state"]["data"]["observations"].append("tamper")
        errors,_=self.verify(doc)
        self.assertTrue(any("final_state_sha256 mismatch" in e for e in errors))

    def test_last_event_must_bind_final_state(self):
        doc=copy.deepcopy(self.document); doc["event_ledger"][-1]["after_hash"]="e"*64
        # Recompute the event hash so the chain itself remains internally consistent.
        event=doc["event_ledger"][-1]
        body={k:event[k] for k in ("seq","kind","before_hash","after_hash","operator_hash","payload","previous_event_hash")}
        event["event_hash"]=digest(body)
        errors,_=self.verify(doc)
        self.assertTrue(any("final event after_hash does not bind final_state" in e for e in errors))

    def test_producer_and_verifier_must_be_distinct(self):
        doc=copy.deepcopy(self.document); doc["producer_id"]=VERIFIER_ID
        errors,_=self.verify(doc)
        self.assertTrue(any("producer_id is not the expected" in e for e in errors))

    def test_expected_commit_is_enforced(self):
        errors,_=self.verify(expected="b"*40)
        self.assertTrue(any("differs from workflow HEAD" in e for e in errors))

    def test_malformed_operator_depth_is_invalid_without_crashing(self):
        doc = copy.deepcopy(self.document)
        doc["operator_versions"][0]["depth"] = "not-an-integer"
        errors, report = self.verify(doc)
        self.assertEqual(report["verdict"], "INVALID")
        self.assertTrue(any("depth must be a non-negative integer" in item for item in errors))

    def test_non_object_operator_version_is_invalid_without_crashing(self):
        doc = copy.deepcopy(self.document)
        doc["operator_versions"][0] = "malformed"
        errors, report = self.verify(doc)
        self.assertEqual(report["verdict"], "INVALID")
        self.assertTrue(any("must be an object" in item for item in errors))

    def test_non_object_control_case_is_invalid_without_crashing(self):
        doc = copy.deepcopy(self.document)
        doc["control_cases"] = [None]
        errors, report = self.verify(doc)
        self.assertEqual(report["verdict"], "INVALID")
        self.assertTrue(errors)

    def test_non_object_final_event_is_invalid_without_crashing(self):
        doc = copy.deepcopy(self.document)
        doc["event_ledger"][-1] = None
        errors, report = self.verify(doc)
        self.assertEqual(report["verdict"], "INVALID")
        self.assertTrue(any("must be an object" in item for item in errors))

    def test_verifier_has_no_producer_module_imports(self):
        source=Path(__file__).with_name("independent_witness_v01.py").read_text(encoding="utf-8")
        tree=ast.parse(source)
        imports=[]
        for node in ast.walk(tree):
            if isinstance(node,ast.Import):
                imports.extend(alias.name for alias in node.names)
            elif isinstance(node,ast.ImportFrom) and node.module:
                imports.append(node.module)
        forbidden={"engine_v0_2","meta_operator","witness_v05","run_operator_genesis"}
        self.assertFalse(forbidden.intersection(imports),forbidden.intersection(imports))


if __name__=="__main__":
    unittest.main(verbosity=2)
