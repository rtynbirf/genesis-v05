#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""WTIE v1.0 executable acceptance tests (stdlib unittest)."""
import unittest
import json
import tempfile
import os
import signal
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from work_type_intelligence_engine import (
    WTIEError, work_type_intelligence_engine, impact_analysis, approve_profile
)
from wtie_witness import create_witness, verify_witness, export_public_key, write_witness
from wtie_decision_ledger import (LedgerError, append_decision, verify_ledger, latest_profile_snapshot, record_profile_proposal, record_profile_approval, record_profile_reclassification, inspect_recovery, recover_torn_tail)


class TestWTIE(unittest.TestCase):
    def setUp(self):
        self.brief = {
            "work_form": "SERIES",
            "purpose": ["EDUCATION", "ENTERTAINMENT"],
            "narrative": "EPISODIC",
            "medium": "3D",
            "distribution": ["STREAMING", "WEB"],
            "deliverables": ["MAIN_RELEASE", "TRAILER"],
            "seasonal": True,
        }
        self.evidence = {
            "work_form": [{"source": "approved-project-brief", "quote": "series"}],
            "purpose": [{"source": "learning-design-brief", "quote": "educational entertainment"}],
            "narrative": [{"source": "series-outline", "quote": "episodes"}],
        }

    def test_series_multidimensional_profile(self):
        result = work_type_intelligence_engine(self.brief, self.evidence)
        self.assertEqual(result["status"], "READY_FOR_APPROVAL")
        self.assertEqual(result["classification"]["purpose"], ["EDUCATION", "ENTERTAINMENT"])
        self.assertEqual(result["hierarchy"], ["PROJECT", "SEASON", "EPISODE", "SEQUENCE", "SCENE", "SHOT"])
        self.assertIn("SERIES_BIBLE", result["required_artifacts"])
        self.assertIn("LEARNING_OBJECTIVES", result["required_artifacts"])

    def test_unknown_critical_fields_are_not_guessed(self):
        result = work_type_intelligence_engine({"work_form": "UNKNOWN"})
        self.assertEqual(result["status"], "NEEDS_HUMAN_REVIEW")
        self.assertIn("purpose", result["critical_unknowns"])
        self.assertEqual(result["classification"]["medium"], ["UNKNOWN"])

    def test_feature_does_not_get_episode_or_season(self):
        result = work_type_intelligence_engine({
            "work_form": "FEATURE", "purpose": "ENTERTAINMENT",
            "narrative": "LINEAR", "medium": "3D"
        })
        self.assertEqual(result["hierarchy"], ["PROJECT", "SEQUENCE", "SCENE", "SHOT"])
        self.assertNotIn("EPISODE", result["hierarchy"])
        self.assertNotIn("SEASON", result["hierarchy"])

    def test_episode_without_parent_conflict(self):
        result = work_type_intelligence_engine({
            "work_form": "SHORT_FILM", "purpose": "ENTERTAINMENT",
            "narrative": "LINEAR", "production_units": ["PROJECT", "EPISODE"]
        })
        self.assertEqual(result["status"], "NEEDS_HUMAN_REVIEW")
        self.assertEqual(result["conflicts"][0]["code"], "EPISODE_WITHOUT_PARENT_WORK")

    def test_trailer_is_deliverable_not_work_form(self):
        result = work_type_intelligence_engine({
            "work_form": "SHORT_FILM", "purpose": "ADVERTISING",
            "narrative": "LINEAR", "deliverables": ["TRAILER"]
        })
        self.assertEqual(result["classification"]["work_form"], ["SHORT_FILM"])
        self.assertEqual(result["classification"]["deliverables"], ["TRAILER"])

    def test_multiple_primary_forms_flagged(self):
        result = work_type_intelligence_engine({
            "work_form": ["FEATURE", "SERIES"], "purpose": "ENTERTAINMENT",
            "narrative": "HYBRID"
        })
        self.assertEqual(result["status"], "NEEDS_HUMAN_REVIEW")
        self.assertIn("MULTIPLE_PRIMARY_WORK_FORMS", [c["code"] for c in result["conflicts"]])

    def test_invalid_category_rejected(self):
        with self.assertRaises(WTIEError):
            work_type_intelligence_engine({"work_form": "PODCAST"})

    def test_evidence_required_to_claim_confidence(self):
        result = work_type_intelligence_engine({
            "work_form": "FEATURE", "purpose": "ENTERTAINMENT", "narrative": "LINEAR"
        })
        self.assertEqual(result["confidence"]["work_form"], 0.0)
        self.assertEqual(result["status"], "READY_FOR_APPROVAL")

    def test_reclassification_impact_is_non_destructive(self):
        old = work_type_intelligence_engine({
            "work_form": "SHORT_FILM", "purpose": "ENTERTAINMENT", "narrative": "LINEAR"
        })
        new = work_type_intelligence_engine({
            "work_form": "SERIES", "purpose": "ENTERTAINMENT", "narrative": "EPISODIC"
        })
        old_copy = repr(old)
        report = impact_analysis(old, new)
        self.assertIn("work_form", report["changed_dimensions"])
        self.assertTrue(report["hierarchy_changed"])
        self.assertTrue(report["approval_required"])
        self.assertFalse(report["history_mutated"])
        self.assertEqual(report["output_record"]["record_type"], "IMPACT_ANALYSIS_REPORT")
        self.assertEqual(report["output_record"]["stable_id"], "WTIE-IMPACT-ANALYSIS-V1")
        self.assertEqual(report["output_record"]["status"], "GENERATED")
        self.assertEqual(repr(old), old_copy)


    def test_impact_analysis_tracks_artifact_and_branch_deltas(self):
        old = {
            "status": "APPROVED",
            "classification": {"work_form": ["SHORT_FILM"]},
            "hierarchy": ["PROJECT", "SCENE"],
            "required_artifacts": ["STORYBOARD"],
            "production_branches": [{"branch": "core_work"}, {"branch": "short_film"}],
        }
        new = {
            "status": "READY_FOR_APPROVAL",
            "classification": {"work_form": ["SERIES"]},
            "hierarchy": ["PROJECT", "SEASON", "EPISODE", "SCENE"],
            "required_artifacts": ["SERIES_BIBLE", "STORYBOARD"],
            "production_branches": [{"branch": "core_work"}, {"branch": "series_continuity"}],
        }
        report = impact_analysis(old, new)
        self.assertEqual(report["artifact_delta"]["added"], ["SERIES_BIBLE"])
        self.assertEqual(report["artifact_delta"]["removed"], [])
        self.assertEqual(report["production_branch_delta"]["added"], ["series_continuity"])
        self.assertEqual(report["production_branch_delta"]["removed"], ["short_film"])
        self.assertIn("production_graph", report["affected_domains"])
        self.assertIn("artifact_dependencies", report["affected_domains"])
        self.assertEqual(old["status"], "APPROVED")

    def test_impact_analysis_rejects_malformed_classification(self):
        with self.assertRaises(WTIEError):
            impact_analysis({"classification": []}, {"classification": {}})

    def test_approval_is_explicit_and_immutable(self):
        proposal = work_type_intelligence_engine({
            "work_form": "FEATURE", "purpose": "ENTERTAINMENT", "narrative": "LINEAR"
        })
        approved = approve_profile(proposal, "producer", "DEC-001")
        self.assertEqual(approved["status"], "APPROVED")
        self.assertEqual(proposal["status"], "READY_FOR_APPROVAL")

    def test_cannot_approve_unresolved_proposal(self):
        proposal = work_type_intelligence_engine({"work_form": "UNKNOWN"})
        with self.assertRaises(WTIEError):
            approve_profile(proposal, "producer", "DEC-002")

    def test_current_production_profile_is_engine_derived_and_evidence_backed(self):
        path = Path(__file__).parent / "GENESIS/production/apo-chemu/WORK_TYPE_PROFILE.json"
        profile = json.loads(path.read_text(encoding="utf-8"))
        result = work_type_intelligence_engine(profile["brief"], profile["evidence"])
        self.assertEqual(result["status"], "READY_FOR_APPROVAL")
        self.assertEqual(result["classification"], profile["expected_classification"])
        self.assertEqual(profile["decision_state"], "PROPOSAL_NOT_APPROVED")
        self.assertNotIn("SEASON", result["hierarchy"])
        self.assertEqual(result["classification"]["medium"], ["UNKNOWN"])

    def test_confidence_range_validation(self):
        with self.assertRaises(WTIEError):
            work_type_intelligence_engine({
                "work_form": "FEATURE", "purpose": "ENTERTAINMENT",
                "narrative": "LINEAR", "confidence": {"work_form": 1.5}
            })

    def test_hierarchy_validation(self):
        with self.assertRaises(WTIEError):
            work_type_intelligence_engine({
                "work_form": "FEATURE", "purpose": "ENTERTAINMENT",
                "narrative": "LINEAR", "production_units": ["SEASON", "EPISODE"]
            })



    def test_hierarchy_parent_order_rejected(self):
        with self.assertRaises(WTIEError):
            work_type_intelligence_engine({
                "work_form": "FEATURE", "purpose": "ENTERTAINMENT",
                "narrative": "LINEAR", "production_units": ["PROJECT", "SHOT", "SCENE"]
            })

    def test_non_object_evidence_rejected(self):
        with self.assertRaises(WTIEError):
            work_type_intelligence_engine({"work_form": "FEATURE"}, [])

    def test_empty_primary_dimension_rejected(self):
        with self.assertRaises(WTIEError):
            work_type_intelligence_engine({
                "work_form": [], "purpose": "ENTERTAINMENT", "narrative": "LINEAR"
            })


    def test_conflicting_evidence_is_preserved_and_blocks_approval(self):
        result = work_type_intelligence_engine(
            {"work_form": "FEATURE", "purpose": "ENTERTAINMENT", "narrative": "LINEAR"},
            {"work_form": [{"source": "brief-A", "value": "SERIES",
                            "timestamp": "2026-12-18T12:00:00Z",
                            "resolution_owner": "producer"}]}
        )
        self.assertEqual(result["status"], "NEEDS_HUMAN_REVIEW")
        self.assertEqual(result["conflicts"][0]["code"], "EVIDENCE_VALUE_DISAGREEMENT")
        self.assertEqual(result["conflicts"][0]["source"], "brief-A")
        self.assertIn("CONFLICTING_CLASSIFICATION_EVIDENCE",
                      [risk["code"] for risk in result["risks"]])

    def test_output_record_contract_is_explicit(self):
        result = work_type_intelligence_engine(
            {"work_form": "FEATURE", "purpose": "ENTERTAINMENT", "narrative": "LINEAR"}
        )
        kinds = {record["record_type"] for record in result["output_records"]}
        self.assertIn("WORK_TYPE_PROFILE", kinds)
        self.assertIn("CLASSIFICATION_DECISION_RECORD", kinds)
        self.assertIn("PROFILE_VALIDATION_REPORT", kinds)
        profile_record = next(r for r in result["output_records"] if r["record_type"] == "WORK_TYPE_PROFILE")
        self.assertEqual(profile_record["stable_id"], "WTIE-WORK_TYPE_PROFILE-V1")
        self.assertEqual(profile_record["version"], "1.0")
        self.assertIn("created_at", profile_record)
        self.assertIn("change_history", profile_record)

    def test_boolean_confidence_is_rejected(self):
        with self.assertRaises(WTIEError):
            work_type_intelligence_engine({
                "work_form": "FEATURE", "purpose": "ENTERTAINMENT", "narrative": "LINEAR",
                "confidence": {"work_form": True}
            })

    def test_blank_decision_id_is_rejected(self):
        proposal = work_type_intelligence_engine({
            "work_form": "FEATURE", "purpose": "ENTERTAINMENT", "narrative": "LINEAR"
        })
        with self.assertRaises(WTIEError):
            approve_profile(proposal, "producer", "   ")


    def test_decision_history_is_append_only_and_hash_chained(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "decisions.jsonl"
            append_decision(path, project_id="P1", profile_id="WTIE-P1",
                            version="1.0", event="PROPOSED",
                            payload={"work_form": "SHORT_FILM"}, actor="system")
            append_decision(path, project_id="P1", profile_id="WTIE-P1",
                            version="1.0", event="APPROVED",
                            payload={"decision_id": "D1"}, actor="producer")
            append_decision(path, project_id="P1", profile_id="WTIE-P1",
                            version="2.0", event="RECLASSIFIED",
                            payload={"work_form": "SERIES"}, actor="producer")
            result = verify_ledger(path)
            self.assertTrue(result["valid"])
            self.assertEqual(result["records"], 3)
            lines = path.read_text(encoding="utf-8").splitlines()
            self.assertEqual([json.loads(x)["version"] for x in lines], ["1.0", "1.0", "2.0"])

    def test_decision_history_detects_tampering(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "decisions.jsonl"
            append_decision(path, project_id="P1", profile_id="WTIE-P1",
                            version="1.0", event="PROPOSED",
                            payload={"work_form": "SHORT_FILM"}, actor="system")
            record = json.loads(path.read_text(encoding="utf-8"))
            record["payload"]["work_form"] = "FEATURE"
            path.write_text(json.dumps(record) + chr(10), encoding="utf-8")
            self.assertFalse(verify_ledger(path)["valid"])

    def test_reclassification_requires_prior_version_and_new_version(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "decisions.jsonl"
            with self.assertRaises(LedgerError):
                append_decision(path, project_id="P1", profile_id="WTIE-P1",
                                version="2.0", event="RECLASSIFIED",
                                payload={}, actor="producer")
            append_decision(path, project_id="P1", profile_id="WTIE-P1",
                            version="1.0", event="PROPOSED", payload={}, actor="system")
            with self.assertRaises(LedgerError):
                append_decision(path, project_id="P1", profile_id="WTIE-P1",
                                version="1.0", event="RECLASSIFIED",
                                payload={}, actor="producer")



    def test_profile_lifecycle_persists_and_restores_snapshots(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "decisions.jsonl"
            proposal = work_type_intelligence_engine({
                "work_form": "SHORT_FILM", "purpose": "ENTERTAINMENT", "narrative": "LINEAR"
            })
            record_profile_proposal(path, project_id="P2", profile_id="WTIE-P2",
                                   version="1.0", profile=proposal, actor="system",
                                   idempotency_key="proposal-v1")
            # A retry with the same idempotency key returns the original record.
            repeated = record_profile_proposal(path, project_id="P2", profile_id="WTIE-P2",
                                               version="1.0", profile=proposal, actor="system",
                                               idempotency_key="proposal-v1")
            self.assertEqual(repeated["sequence"], 1)
            approved = approve_profile(proposal, "producer", "DEC-P2-1")
            record_profile_approval(path, project_id="P2", profile_id="WTIE-P2",
                                    version="1.0", approved_profile=approved, actor="producer",
                                    idempotency_key="approval-v1")
            restored = latest_profile_snapshot(path, project_id="P2", profile_id="WTIE-P2")
            self.assertEqual(restored["event"], "APPROVED")
            self.assertEqual(restored["profile"]["status"], "APPROVED")
            self.assertEqual(verify_ledger(path)["records"], 2)

    def test_reclassification_requires_impact_gate_and_restores_new_version(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "decisions.jsonl"
            old = work_type_intelligence_engine({
                "work_form": "SHORT_FILM", "purpose": "ENTERTAINMENT", "narrative": "LINEAR"
            })
            record_profile_proposal(path, project_id="P3", profile_id="WTIE-P3",
                                    version="1.0", profile=old, actor="system")
            old_approved = approve_profile(old, "producer", "DEC-P3-1")
            record_profile_approval(path, project_id="P3", profile_id="WTIE-P3",
                                    version="1.0", approved_profile=old_approved, actor="producer")
            new = work_type_intelligence_engine({
                "work_form": "SERIES", "purpose": "ENTERTAINMENT", "narrative": "EPISODIC"
            })
            impact = impact_analysis(old, new)
            with self.assertRaises(LedgerError):
                record_profile_reclassification(path, project_id="P3", profile_id="WTIE-P3",
                                                version="2.0", proposed_profile=new,
                                                impact_report={}, actor="producer")
            record_profile_reclassification(path, project_id="P3", profile_id="WTIE-P3",
                                            version="2.0", proposed_profile=new,
                                            impact_report=impact, actor="producer")
            approved_new = approve_profile(new, "producer", "DEC-P3-2")
            record_profile_approval(path, project_id="P3", profile_id="WTIE-P3",
                                    version="2.0", approved_profile=approved_new, actor="producer")
            restored = latest_profile_snapshot(path, project_id="P3", profile_id="WTIE-P3")
            self.assertEqual(restored["version"], "2.0")
            self.assertEqual(restored["event"], "APPROVED")
            self.assertEqual(restored["profile"]["classification"]["work_form"], ["SERIES"])

    def test_ledger_verifier_rejects_sequence_corruption(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "decisions.jsonl"
            append_decision(path, project_id="P4", profile_id="WTIE-P4",
                            version="1.0", event="PROPOSED", payload={}, actor="system")
            record = json.loads(path.read_text(encoding="utf-8"))
            record["sequence"] = 7
            # Re-signing the altered record must still fail sequence validation.
            unsigned = dict(record)
            unsigned.pop("record_hash", None)
            import hashlib
            canonical = json.dumps(unsigned, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
            record["record_hash"] = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
            path.write_text(json.dumps(record) + chr(10), encoding="utf-8")
            self.assertEqual(verify_ledger(path)["error"], "INVALID_SEQUENCE")




    def test_concurrent_writers_preserve_unique_sequence_and_hash_chain(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "decisions.jsonl"
            def write_one(index):
                return append_decision(
                    path, project_id=f"PX{index}", profile_id=f"WTIE-PX{index}",
                    version="1.0", event="PROPOSED", payload={"index": index},
                    actor="test", idempotency_key=f"parallel-{index}"
                )
            with ThreadPoolExecutor(max_workers=8) as pool:
                results = list(pool.map(write_one, range(24)))
            state = verify_ledger(path)
            self.assertTrue(state["valid"])
            self.assertEqual(state["records"], 24)
            sequences = sorted(item["sequence"] for item in results)
            self.assertEqual(sequences, list(range(1, 25)))

    def test_approval_without_matching_proposal_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "decisions.jsonl"
            with self.assertRaises(LedgerError):
                append_decision(path, project_id="P5", profile_id="WTIE-P5",
                                version="1.0", event="APPROVED",
                                payload={}, actor="producer")
            self.assertEqual(verify_ledger(path)["records"], 0)




    def test_torn_final_record_is_detected_and_not_silently_repaired(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "decisions.jsonl"
            append_decision(path, project_id="P6", profile_id="WTIE-P6",
                            version="1.0", event="PROPOSED", payload={}, actor="system")
            original = path.read_bytes()
            path.write_bytes(original + b'{"sequence":2')
            result = verify_ledger(path)
            self.assertFalse(result["valid"])
            self.assertEqual(result["error"], "TRUNCATED_FINAL_RECORD")
            self.assertEqual(result["verified_records"], 1)
            report = inspect_recovery(path)
            self.assertEqual(report["status"], "RECOVERY_CANDIDATE")
            self.assertEqual(report["verified_records"], 1)
            self.assertTrue(report["requires_explicit_operator_approval"])
            self.assertFalse(report["mutation_performed"])
            self.assertEqual(path.read_bytes(), original + b'{"sequence":2')




    def test_mid_ledger_corruption_is_blocked_not_recovery_candidate(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "decisions.jsonl"
            append_decision(path, project_id="P7", profile_id="WTIE-P7",
                            version="1.0", event="PROPOSED", payload={}, actor="system")
            append_decision(path, project_id="P8", profile_id="WTIE-P8",
                            version="1.0", event="PROPOSED", payload={}, actor="system")
            lines = path.read_bytes().splitlines(keepends=True)
            lines[0] = lines[0].replace(b'"actor":"system"', b'"actor":"tampered"')
            path.write_bytes(b"".join(lines))
            before = path.read_bytes()
            report = inspect_recovery(path)
            self.assertEqual(report["status"], "BLOCKED_CORRUPTION")
            self.assertFalse(report["mutation_performed"])
            self.assertEqual(path.read_bytes(), before)




    def test_recovery_requires_approval_and_creates_verified_copy(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "damaged.jsonl"
            backup = root / "evidence" / "damaged.original.jsonl"
            recovered = root / "recovered" / "decisions.jsonl"
            append_decision(source, project_id="P9", profile_id="WTIE-P9",
                            version="1.0", event="PROPOSED",
                            payload={"safe": True}, actor="system")
            complete = source.read_bytes()
            damaged = complete + b'{"partial":'
            source.write_bytes(damaged)
            with self.assertRaises(LedgerError):
                recover_torn_tail(source, backup_path=backup, recovered_path=recovered,
                                   approved_by="operator", approval_id="APP-1")
            self.assertFalse(backup.exists())
            self.assertFalse(recovered.exists())
            report = recover_torn_tail(
                source, backup_path=backup, recovered_path=recovered,
                approved_by="operator", approval_id="APP-1",
                approval_granted=True
            )
            self.assertEqual(report["status"], "RECOVERED_COPY_VERIFIED")
            self.assertEqual(backup.read_bytes(), damaged)
            self.assertEqual(recovered.read_bytes(), complete)
            self.assertTrue(verify_ledger(recovered)["valid"])
            self.assertEqual(report["recovered_records"], 1)
            self.assertEqual(report["discarded_unverified_tail_bytes"], len(b'{"partial":'))
            self.assertFalse(report["source_mutated"])
            self.assertEqual(source.read_bytes(), damaged)
            with self.assertRaises(FileExistsError):
                recover_torn_tail(
                    source, backup_path=backup, recovered_path=root / "other.jsonl",
                    approved_by="operator", approval_id="APP-2", approval_granted=True
                )




    @unittest.skipIf(os.name == "nt", "SIGKILL process semantics are POSIX-specific")
    def test_sigkill_during_append_leaves_detectable_torn_tail(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "decisions.jsonl"
            append_decision(path, project_id="P10", profile_id="WTIE-P10",
                            version="1.0", event="PROPOSED",
                            payload={"durable": True}, actor="system")
            complete = path.read_bytes()
            script = (
                "import os, signal, sys\n"
                "fd = os.open(sys.argv[1], os.O_WRONLY | os.O_APPEND)\n"
                "os.write(fd, b'{\"sequence\":2,\"partial\":')\n"
                "os.fsync(fd)\n"
                "os.kill(os.getpid(), signal.SIGKILL)\n"
            )
            child = subprocess.Popen([sys.executable, "-c", script, str(path)])
            child.wait(timeout=10)
            self.assertEqual(child.returncode, -signal.SIGKILL)
            state = verify_ledger(path)
            self.assertFalse(state["valid"])
            self.assertEqual(state["error"], "TRUNCATED_FINAL_RECORD")
            self.assertEqual(state["verified_records"], 1)
            self.assertEqual(path.read_bytes()[:len(complete)], complete)




    @unittest.skipIf(os.name == "nt", "multiprocess lock test currently targets POSIX")
    def test_two_processes_cannot_overwrite_same_recovery_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "damaged.jsonl"
            backup = root / "evidence" / "original.jsonl"
            recovered = root / "recovered" / "decisions.jsonl"
            append_decision(source, project_id="P11", profile_id="WTIE-P11",
                            version="1.0", event="PROPOSED",
                            payload={"durable": True}, actor="system")
            complete = source.read_bytes()
            source.write_bytes(complete + b'{"unfinished":')
            module_dir = str(Path(__file__).resolve().parent)
            child_script = (
                "import json, sys\n"
                "sys.path.insert(0, sys.argv[1])\n"
                "from wtie_decision_ledger import recover_torn_tail\n"
                "try:\n"
                " r=recover_torn_tail(sys.argv[2], backup_path=sys.argv[3], "
                "recovered_path=sys.argv[4], approved_by='operator', "
                "approval_id='APP-CONCURRENT', approval_granted=True)\n"
                " print(json.dumps({'status':'OK','hash':r['recovered_file_sha256']}))\n"
                "except Exception as e:\n"
                " print(json.dumps({'status':'ERROR','type':type(e).__name__}))\n"
            )
            args = [sys.executable, "-c", child_script, module_dir,
                    str(source), str(backup), str(recovered)]
            children = [subprocess.Popen(args, stdout=subprocess.PIPE,
                                         stderr=subprocess.PIPE, text=True)
                        for _ in range(2)]
            outputs = [child.communicate(timeout=15) for child in children]
            results = [json.loads(out[0].strip()) for out in outputs]
            self.assertEqual(sum(r["status"] == "OK" for r in results), 1)
            self.assertEqual(sum(r["status"] == "ERROR" for r in results), 1)
            self.assertEqual(backup.read_bytes(), complete + b'{"unfinished":')
            self.assertEqual(recovered.read_bytes(), complete)
            self.assertEqual(source.read_bytes(), complete + b'{"unfinished":')
            self.assertTrue(verify_ledger(recovered)["valid"])




    def test_ed25519_witness_verifies_checkpoint_and_detects_rewritten_history(self):
        try:
            from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
        except ImportError:
            self.skipTest("cryptography package unavailable")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            ledger = root / "decisions.jsonl"
            append_decision(ledger, project_id="P12", profile_id="WTIE-P12",
                            version="1.0", event="PROPOSED",
                            payload={"work_form": "SHORT_FILM"}, actor="system")
            private_key = Ed25519PrivateKey.generate()
            public_key = export_public_key(private_key)
            witness = create_witness(ledger, private_key, key_id="genesis-test-key-1")
            witness_path = root / "external-witness.json"
            digest = write_witness(witness_path, witness)
            self.assertEqual(len(digest), 64)
            self.assertTrue(verify_witness(ledger, witness, public_key)["valid"])
            self.assertEqual(verify_witness(ledger, witness, bytes(32))["error"],
                             "SIGNATURE_INVALID")
            altered = dict(witness)
            altered["chain_head"] = "f" * 64
            self.assertEqual(verify_witness(ledger, altered, public_key)["error"],
                             "SIGNATURE_INVALID")
            # Rewrite the complete history with a valid new hash chain.
            record = json.loads(ledger.read_text(encoding="utf-8"))
            record["payload"]["work_form"] = "FEATURE"
            unsigned = dict(record)
            unsigned.pop("record_hash", None)
            import hashlib
            canonical = json.dumps(unsigned, ensure_ascii=False, sort_keys=True,
                                   separators=(",", ":"))
            record["record_hash"] = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
            ledger.write_text(json.dumps(record, ensure_ascii=False,
                                         sort_keys=True, separators=(",", ":")) + chr(10),
                              encoding="utf-8")
            self.assertTrue(verify_ledger(ledger)["valid"])
            self.assertEqual(verify_witness(ledger, witness, public_key)["error"],
                             "CHECKPOINT_MISMATCH")
            with self.assertRaises(FileExistsError):
                write_witness(witness_path, witness)


if __name__ == "__main__":
    unittest.main(verbosity=2)
