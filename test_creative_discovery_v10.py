#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Тесты Creative Discovery v0.10 — порождение и отбор художественных гипотез.

Регрессионный каркас: детерминизм, fail-closed на неполном контракте,
исполнимые проверки кандидатов, совместимость с IntentSpec v0.6/0.8.
"""
import copy
import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import creative_discovery_v10 as cd
from runtime_v06 import ArtifactRegistry

sys.path.insert(0, str(Path(__file__).resolve().parent / "AAPS" / "integrations"))
from singulyar_intent_adapter import approval_requirement_for, build_review_intent


def _axis(axis_id: str, variants: list[dict]) -> dict:
    return {"id": axis_id, "variants": variants}


def _base_request() -> dict:
    """Минимальный корректный запрос: 3 оси, 8 комбинаций, 4 бита."""
    carrier = _axis("carrier", [
        {
            "id": "transforming_object",
            "pitch": "Явление «{subject}» раскрывается через объект, меняющийся на глазах",
            "beats": [
                {"beat": "setup", "tags": ["знак"], "seconds": 50},
                {"beat": "stimulus", "tags": ["знание"], "seconds": 40},
                {"beat": "turn", "tags": ["знание"], "seconds": 40},
                {"beat": "resolution", "tags": ["знак", "знание"], "seconds": 40},
            ],
        },
        {
            "id": "journey_inside",
            "pitch": "Герой путешествует внутрь «{subject}» и видит его устройство",
            "beats": [
                {"beat": "setup", "tags": ["знание"], "seconds": 60},
                {"beat": "stimulus", "tags": ["знак"], "seconds": 40},
                {"beat": "turn", "tags": ["знак", "знание"], "seconds": 40},
                {"beat": "resolution", "tags": ["знание"], "seconds": 40},
            ],
        },
    ])
    vantage = _axis("vantage", [
        {
            "id": "macro_detail",
            "pitch": "Камера живёт в макро-детали, мир больше героев",
            "beats": [
                {"beat": "setup", "tags": ["знак"], "seconds": 20},
                {"beat": "turn", "tags": ["знание"], "seconds": 20},
            ],
        },
        {
            "id": "hero_gaze",
            "pitch": "Зритель видит глазами героя-ребёнка",
            "beats": [
                {"beat": "stimulus", "tags": ["знание"], "seconds": 25},
                {"beat": "resolution", "tags": ["знак"], "seconds": 15},
            ],
        },
    ])
    frame = _axis("dramaturgy_frame", [
        {
            "id": "question_search",
            "pitch": "Рамка: вопрос ведёт к поиску и находке",
            "beats": [
                {"beat": "setup", "tags": ["знание"], "seconds": 10},
                {"beat": "stimulus", "tags": ["знак"], "seconds": 10},
                {"beat": "resolution", "tags": ["знание"], "seconds": 10},
            ],
        },
        {
            "id": "failure_insight",
            "pitch": "Рамка: неудача оборачивается озарением",
            "beats": [
                {"beat": "setup", "tags": ["знак"], "seconds": 15},
                {"beat": "turn", "tags": ["знание"], "seconds": 15},
                {"beat": "resolution", "tags": ["знак"], "seconds": 10},
            ],
        },
    ])
    return {
        "schema_version": cd.REQUEST_SCHEMA,
        "discovery_id": "DISC-TEST-001",
        "intent": {
            "intent_id": "APO-EP-TEST",
            "objective": "Раскрыть тему для детской серии «А ПОЧЕМУ?»",
            "subject": "знак сохраняет знание",
            "required_outputs": ["story_reel_plan"],
            "duration_budget_s": {"min": 120, "max": 400},
            "must_not_say": ["формула", "термин"],
            "required_expressions": ["знак", "знание"],
            "required_beats": ["setup", "stimulus", "turn", "resolution"],
        },
        "criteria": [
            {"id": "distinct", "kind": "pairwise_distinctiveness", "weight": 0.4},
            {"id": "balance", "kind": "beat_balance", "weight": 0.3},
            {"id": "margin", "kind": "duration_margin", "weight": 0.2},
            {"id": "depth", "kind": "expression_depth", "weight": 0.1},
        ],
        "axes": [carrier, vantage, frame],
        "incompatibilities": [["carrier:journey_inside", "vantage:macro_detail"]],
        "selection": {"max_candidates": 12, "min_pairwise_distance": 1},
    }


class TestValidation(unittest.TestCase):
    def test_valid_request_passes(self):
        self.assertEqual(cd.validate_request(_base_request()), [])

    def test_criteria_weights_must_sum_to_one(self):
        req = _base_request()
        req["criteria"][0]["weight"] = 0.9
        errors = cd.validate_request(req)
        self.assertTrue(any("sum to 1.0" in e for e in errors))

    def test_unknown_metric_kind_blocked(self):
        req = _base_request()
        req["criteria"][0]["kind"] = "vibe"
        errors = cd.validate_request(req)
        self.assertTrue(any("kind" in e for e in errors))

    def test_beat_outside_required_beats_rejected(self):
        req = _base_request()
        req["axes"][0]["variants"][0]["beats"][0]["beat"] = "climax"
        errors = cd.validate_request(req)
        self.assertTrue(any("not in intent.required_beats" in e for e in errors))

    def test_empty_request_blocked(self):
        report = cd.run_discovery({})
        self.assertEqual(report["status"], "BLOCKED")
        self.assertTrue(report["blockers"])
        self.assertTrue(all(b["kind"] == "invalid_request" for b in report["blockers"]))


class TestGates(unittest.TestCase):
    def run_discovery(self, req):
        return cd.run_discovery(req)

    def test_generation_yields_all_combinations(self):
        report = self.run_discovery(_base_request())
        # 2*2*2 = 8 комбинаций, все порождены и все получили вердикт
        self.assertEqual(report["counts"]["generated"], 8)
        self.assertEqual(
            report["counts"]["generated"],
            report["counts"]["eligible"] + report["counts"]["rejected"]
            + report["counts"]["excluded_rephrase"],
        )

    def test_incompatibility_gate_rejects_with_reason(self):
        req = _base_request()
        req["incompatibilities"] = [["carrier:transforming_object", "vantage:macro_detail"],
                                     ["carrier:transforming_object", "vantage:hero_gaze"]]
        report = self.run_discovery(req)
        rejected = [c for c in report["candidates"]
                    if c["axes"]["carrier"] == "transforming_object"]
        self.assertTrue(rejected)
        self.assertTrue(all(c["verdict"] == "REJECTED" for c in rejected))
        self.assertTrue(all(
            any("axis incompatibility" in r for r in c["reasons"]) for c in rejected
        ))

    def test_must_not_say_gate(self):
        req = _base_request()
        req["axes"][0]["variants"][0]["pitch"] = "Формула раскрывает «{subject}»"
        report = self.run_discovery(req)
        affected = [c for c in report["candidates"]
                    if c["axes"]["carrier"] == "transforming_object"]
        self.assertTrue(affected)
        self.assertTrue(all(c["verdict"] == "REJECTED" for c in affected))
        self.assertTrue(all(
            any("must_not_say" in r for r in c["reasons"]) for c in affected
        ))

    def test_duration_budget_gate(self):
        req = _base_request()
        req["intent"]["duration_budget_s"] = {"min": 10, "max": 20}
        report = self.run_discovery(req)
        self.assertEqual(report["counts"]["eligible"], 0)
        self.assertEqual(report["status"], "BLOCKED")
        self.assertTrue(all(
            any("outside budget" in r for r in c["reasons"])
            for c in report["candidates"]
        ))

    def test_coverage_gate(self):
        req = _base_request()
        req["intent"]["required_expressions"] = ["знак", "знание", "память"]
        report = self.run_discovery(req)
        self.assertEqual(report["counts"]["eligible"], 0)
        self.assertTrue(all(
            any("not covered" in r for r in c["reasons"])
            for c in report["candidates"]
        ))

    def test_structure_gate_wrong_order(self):
        req = _base_request()
        # Вариант даёт биты в порядке, отличном от канонического
        req["intent"]["required_beats"] = ["turn", "setup", "stimulus", "resolution"]
        report = self.run_discovery(req)
        self.assertEqual(report["counts"]["eligible"], 0)
        self.assertTrue(all(
            any("structure mismatch" in r for r in c["reasons"])
            for c in report["candidates"]
        ))


class TestSelection(unittest.TestCase):
    def test_selection_is_deterministic(self):
        first = cd.run_discovery(_base_request())
        second = cd.run_discovery(_base_request())
        self.assertEqual(first["status"], "SELECTED")
        self.assertEqual(
            first["selection"]["hypothesis_id"],
            second["selection"]["hypothesis_id"],
        )
        self.assertEqual(first["provenance"]["request_sha256"],
                         second["provenance"]["request_sha256"])

    def test_distinct_hypotheses_survive(self):
        report = cd.run_discovery(_base_request())
        self.assertGreaterEqual(report["counts"]["shortlisted"], 2)
        # Различимость отобранных: расстояние >= 1 по осям
        axes_ids = [axis["id"] for axis in _base_request()["axes"]]
        short_axes = [c["axes"] for c in report["candidates"]
                      if c["verdict"] == "ELIGIBLE" and c.get("score") is not None]
        for i, a in enumerate(short_axes):
            for b in short_axes[i + 1:]:
                self.assertGreaterEqual(cd._hamming(a, b, axes_ids), 1)

    def test_rephrase_threshold_excludes_close_pairs(self):
        req = _base_request()
        # 3 оси: порог 3 = совпадение по всем осям запрещено, любых два разных >= 1
        req["selection"]["min_pairwise_distance"] = 3
        report = cd.run_discovery(req)
        # С shortlist останутся кандидаты, попарно различимые по всем трём осям
        self.assertGreaterEqual(report["counts"]["shortlisted"], 1)
        excluded = [c for c in report["candidates"]
                    if c["verdict"] == "EXCLUDED_REPHRASE"]
        self.assertTrue(excluded)
        self.assertTrue(all(
            any("too close to" in r for r in c["reasons"]) for c in excluded
        ))

    def test_no_distinct_hypotheses_is_blocked(self):
        req = _base_request()
        # Одна ось с одним вариантом невозможна по контракту; душим бюджетом
        # и несовместимостями так, чтобы осталась единственная допустимая пара
        req["axes"] = req["axes"][:1]
        req["axes"][0]["variants"] = req["axes"][0]["variants"][:1]
        report = cd.run_discovery(req)
        self.assertEqual(report["status"], "BLOCKED")
        blockers = report.get("blockers", [])
        self.assertTrue(any(b["kind"] == "invalid_request" for b in blockers))


class TestIntegration(unittest.TestCase):
    def test_intent_spec_roundtrip(self):
        from planner_v06 import IntentSpec

        report = cd.run_discovery(_base_request())
        payload = report["intent_spec"]
        spec = IntentSpec.from_mapping(payload)
        spec.validate()
        self.assertEqual(
            spec.intent_id,
            f"DISC-TEST-001-{report['selection']['hypothesis_id']}",
        )
        self.assertEqual(spec.objective, report["selection"]["pitch"])
        self.assertEqual(tuple(spec.required_outputs), ("story_reel_plan",))
        self.assertEqual(spec.preferences["discovery_id"], "DISC-TEST-001")

    def test_report_schema_and_counts_consistency(self):
        report = cd.run_discovery(_base_request())
        self.assertEqual(report["schema"], cd.SCHEMA)
        counts = report["counts"]
        self.assertEqual(
            counts["generated"],
            counts["eligible"] + counts["rejected"] + counts["excluded_rephrase"],
        )
        self.assertEqual(len(report["candidates"]), counts["generated"])
        # Числа только из прогона: счётчики совпадают с фактическим содержимым
        verdicts = [c["verdict"] for c in report["candidates"]]
        self.assertEqual(verdicts.count("REJECTED"), counts["rejected"])
        self.assertEqual(verdicts.count("EXCLUDED_REPHRASE"), counts["excluded_rephrase"])

    def test_scores_within_unit_range(self):
        report = cd.run_discovery(_base_request())
        for cand in report["candidates"]:
            if cand["verdict"] == "ELIGIBLE":
                self.assertGreaterEqual(cand["score"], 0.0)
                self.assertLessEqual(cand["score"], 1.0)
                for value in cand["metrics"].values():
                    self.assertGreaterEqual(value, 0.0)
                    self.assertLessEqual(value, 1.0)

    def test_cli_writes_report(self):
        import subprocess
        import tempfile

        req_path = Path(tempfile.mkdtemp()) / "request.json"
        out_path = req_path.parent / "report.json"
        req_path.write_text(
            json.dumps(_base_request(), ensure_ascii=False), encoding="utf-8"
        )
        proc = subprocess.run(
            [sys.executable, str(Path(cd.__file__).resolve()),
             str(req_path), f"--out={out_path}"],
            capture_output=True, text=True,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        report = json.loads(out_path.read_text(encoding="utf-8"))
        self.assertEqual(report["status"], "SELECTED")


class TestProtohumanContextPerturbationExperiment(unittest.TestCase):
    """Pre-registered structural pilot; not a test of subjective meaning."""

    def test_multi_candidate_search_recovers_after_context_constraint_changes(self):
        # Frozen baseline: this one-path candidate is valid before perturbation.
        baseline_axes = {
            "carrier": "transforming_object",
            "vantage": "macro_detail",
            "dramaturgy_frame": "question_search",
        }
        baseline_request = _base_request()
        baseline_report = cd.run_discovery(baseline_request)
        self.assertEqual(baseline_report["status"], "SELECTED")
        baseline_candidate = next(
            item for item in baseline_report["candidates"]
            if item["axes"] == baseline_axes
        )
        self.assertEqual(baseline_candidate["verdict"], "ELIGIBLE")

        # Pre-registered context perturbation: the selected one-path carrier
        # may no longer use the word "объект". No other input is changed.
        perturbed_request = copy.deepcopy(baseline_request)
        perturbed_request["discovery_id"] = "DISC-TEST-001-CONTEXT-PERTURBED"
        perturbed_request["intent"]["must_not_say"] = [
            *perturbed_request["intent"]["must_not_say"], "объект"
        ]
        perturbed_report = cd.run_discovery(perturbed_request)
        self.assertEqual(perturbed_report["status"], "SELECTED")

        single_path_after = next(
            item for item in perturbed_report["candidates"]
            if item["axes"] == baseline_axes
        )
        self.assertEqual(single_path_after["verdict"], "REJECTED")
        self.assertTrue(any("must_not_say" in reason for reason in single_path_after["reasons"]))

        # The multi-candidate path must retain at least one distinct feasible
        # alternative instead of silently preserving the invalidated choice.
        alternatives = [
            item for item in perturbed_report["candidates"]
            if item["verdict"] == "ELIGIBLE"
        ]
        self.assertTrue(alternatives)
        self.assertNotEqual(perturbed_report["selection"]["axes"], baseline_axes)
        self.assertEqual(
            perturbed_report["provenance"]["request_sha256"],
            cd._sha256(perturbed_request),
        )
        self.assertEqual(
            baseline_report["provenance"]["request_sha256"],
            cd._sha256(baseline_request),
        )


class TestStructuralDiversityBoundary(unittest.TestCase):
    def test_different_axis_ids_do_not_establish_semantic_novelty(self):
        request = _base_request()
        variants = request["axes"][0]["variants"]
        # Adversarial fixture: distinct identifiers, identical authored content.
        variants[1]["pitch"] = variants[0]["pitch"]
        variants[1]["beats"] = copy.deepcopy(variants[0]["beats"])

        report = cd.run_discovery(request)
        self.assertEqual(report["status"], "SELECTED")
        left = next(
            item for item in report["candidates"]
            if item["axes"] == {
                "carrier": "transforming_object",
                "vantage": "hero_gaze",
                "dramaturgy_frame": "question_search",
            }
        )
        right = next(
            item for item in report["candidates"]
            if item["axes"] == {
                "carrier": "journey_inside",
                "vantage": "hero_gaze",
                "dramaturgy_frame": "question_search",
            }
        )
        self.assertEqual(left["verdict"], "ELIGIBLE")
        self.assertEqual(right["verdict"], "ELIGIBLE")
        self.assertEqual(left["pitch"], right["pitch"])
        self.assertEqual(left["beats"], right["beats"])
        self.assertEqual(cd._hamming(left["axes"], right["axes"], ["carrier", "vantage", "dramaturgy_frame"]), 1)
        self.assertEqual(
            report["diversity_assurance"]["level"],
            "STRUCTURAL_AXIS_DISTANCE_ONLY",
        )
        self.assertFalse(report["diversity_assurance"]["semantic_equivalence_checked"])


class TestProtohumanConflictingSourceCorrectionsExperiment(unittest.TestCase):
    """Bounded synthetic pilot: preserve conflict; never choose a source automatically."""

    def test_conflicting_sources_survive_registry_reload_and_require_pending_review(self):
        repo_root = Path(__file__).resolve().parent
        fixture_path = (
            repo_root / "AAPS" / "research"
            / "PROTOHUMAN-002_conflicting_source_corrections_fixture.v0.1.0.json"
        )
        fixture = json.loads(fixture_path.read_text(encoding="utf-8"))
        self.assertEqual(fixture["status"], "PRE_REGISTERED")
        self.assertEqual(len(fixture["corrections"]), 2)

        with tempfile.TemporaryDirectory() as tmp:
            registry_path = Path(tmp) / "artifact-registry"
            registry = ArtifactRegistry(storage_dir=registry_path)
            source_records = {}
            for correction in fixture["corrections"]:
                source_id = correction["source_id"]
                artifact_name = "source_correction_" + source_id
                artifact_id = registry.publish(
                    artifact_name,
                    correction,
                    producer="unverified-source:" + source_id,
                )
                record = registry.get(artifact_name)
                self.assertEqual(record["artifact_id"], artifact_id)
                self.assertEqual(record["value"], correction)
                self.assertEqual(record["producer"], "unverified-source:" + source_id)
                source_records[source_id] = record

            self.assertEqual(len({r["artifact_id"] for r in source_records.values()}), 2)
            claim_values = {
                record["value"]["claim_value"] for record in source_records.values()
            }
            conflict = len(claim_values) > 1
            self.assertTrue(conflict)

            ordered_sources = [
                {
                    "source_id": correction["source_id"],
                    "source_revision": correction["source_revision"],
                    "evidence_ref": correction["evidence_ref"],
                    "artifact_id": source_records[correction["source_id"]]["artifact_id"],
                    "claim_value": correction["claim_value"],
                    "source_identity_status": correction["source_identity_status"],
                    "evidence_status": correction["evidence_status"],
                }
                for correction in fixture["corrections"]
            ]
            conflict_bundle = {
                "schema": "protohuman.source-conflict.v1",
                "experiment_id": fixture["experiment_id"],
                "claim_key": fixture["claim_key"],
                "status": "UNKNOWN_CONFLICT" if conflict else "CONSISTENT_UNVERIFIED",
                "sources": ordered_sources,
                "selected_correction": None,
                "automatic_resolution": False,
                "source_identity_authenticated": False,
                "semantic_review_required": True,
            }
            parents = {
                "source_" + source_id: record["artifact_id"]
                for source_id, record in source_records.items()
            }
            conflict_artifact_id = registry.publish(
                "protohuman_source_conflict",
                conflict_bundle,
                producer="protohuman-conflict-experiment",
                parent_artifacts=parents,
            )

            # Reload through the existing registry; its content/provenance checks
            # must preserve both source records and the conflict's parent lineage.
            reopened = ArtifactRegistry(storage_dir=registry_path)
            stored_conflict = reopened.get("protohuman_source_conflict")
            self.assertEqual(stored_conflict["artifact_id"], conflict_artifact_id)
            self.assertEqual(stored_conflict["value"]["status"], "UNKNOWN_CONFLICT")
            self.assertIsNone(stored_conflict["value"]["selected_correction"])
            self.assertFalse(stored_conflict["value"]["automatic_resolution"])
            self.assertEqual(stored_conflict["parent_artifacts"], parents)
            for source_id, record in source_records.items():
                restored = reopened.get("source_correction_" + source_id)
                self.assertEqual(restored["artifact_id"], record["artifact_id"])
                self.assertEqual(restored["value"]["source_id"], source_id)

            # Existing AAPS adapter can bind a review request to this exact conflict
            # artifact. It is deliberately left PENDING: the digest is not identity
            # authentication and must not be treated as an approval signature.
            review = build_review_intent(
                intent_id="PROTOHUMAN-002-REVIEW",
                artifact_id=conflict_artifact_id,
                artifact_ref="GENESIS-ARTIFACT-REGISTRY://" + conflict_artifact_id,
                requested_action="review_conflicting_source_corrections",
                reviewer_id="human:owner",
                rationale="Two unverified source records conflict; semantic resolution requires human review.",
            )
            self.assertEqual(
                approval_requirement_for(review),
                "singulyar-review:" + review["binding_sha256"],
            )
            self.assertEqual(review["review"]["status"], "PENDING")
            self.assertEqual(review["review"]["approval_evidence"], [])
            self.assertFalse(review["transport"]["consent"])
            self.assertFalse(review["transport"]["sent"])
            self.assertFalse(review["release_authority"])


if __name__ == "__main__":
    unittest.main()
