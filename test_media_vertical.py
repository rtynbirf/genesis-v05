"""Media probe / synth / QC vertical slice tests (TZ phases D2 + E-lite).

Fixtures only: no production tree is touched; blobs live in a temp
content-addressed store. Deterministic, stdlib-first, ffprobe-optional.
"""
import json
import shutil
import tempfile
import unittest
from hashlib import sha256
from pathlib import Path

from intent_runtime import IntentRuntime, builtin_handlers, run_file
from media_probe import detect_signature, probe_bytes, probe_path
from media_qc_capability import make_media_qc
from media_synth_capability import synth_wav
from qc_capability import evaluate_artifact, load_qc_registry


def _media_qc_handlers(store: str) -> dict:
    handlers = builtin_handlers()
    handlers["core.media_qc"] = make_media_qc(store)
    return handlers


def _vertical_intent():
    return json.loads(
        (Path(__file__).resolve().parent / "examples" / "intent_media_vertical.json").read_text(
            encoding="utf-8"
        )
    )


class MediaProbeTests(unittest.TestCase):
    def test_wav_signature_and_stdlib_duration(self):
        with tempfile.TemporaryDirectory() as tmp:
            wav = Path(tmp) / "tone.wav"
            inputs = {
                "label": "probe",
                "base_hz": 440.0,
            }
            animatic = {
                "kind": "animatic_package",
                "duration_s": 1.5,
                "frames": [{"id": "F01"}, {"id": "F02"}],
            }

            class FakeArt:
                content = animatic
                content_hash = "deadbeef"

            payload = synth_wav(inputs, {"anim": FakeArt()})
            data = payload["__genesis_blob__"]
            wav.write_bytes(data)
            report = probe_path(wav)
            self.assertEqual(report["media_type"], "audio/wav")
            self.assertTrue(report["known_signature"])
            self.assertFalse(report["zero_bytes"])
            self.assertIsNotNone(report["duration_s"])
            self.assertGreater(report["duration_s"], 1.0)
            self.assertEqual(report["probe_source"], "wave")
            self.assertEqual(report["channels"], 1)
            self.assertEqual(report["sample_rate"], 8000)

    def test_unknown_and_text_signatures(self):
        self.assertFalse(detect_signature(b"")["known_signature"])
        self.assertEqual(detect_signature(b"")["media_type"], "unknown")
        unknown = detect_signature(bytes(range(256)))
        self.assertFalse(unknown["known_signature"])
        text = detect_signature("plain fixture text".encode())
        self.assertEqual(text["media_type"], "text/plain")
        self.assertTrue(text["known_signature"])
        js = detect_signature(b'{"kind": "x"}')
        self.assertEqual(js["media_type"], "application/json")

    def test_mp4_signature_detected_without_duration(self):
        data = b"\x00\x00\x00\x18ftypmp42\x00\x00\x00\x00mp42isom" + b"\x00" * 32
        report = probe_bytes(data, suffix=".mp4")
        self.assertEqual(report["media_type"], "video/mp4")
        self.assertTrue(report["known_signature"])
        self.assertIsNone(report["duration_s"])
        self.assertTrue(report["size_bytes"] > 0)

    def test_png_signature(self):
        data = b"\x89PNG\r\n\x1a\n" + b"\x00" * 16
        self.assertEqual(probe_bytes(data)["media_type"], "image/png")

    def test_synth_is_deterministic_and_fails_without_animatic(self):
        from intent_runtime import ContractError

        animatic = {
            "kind": "animatic_package",
            "duration_s": 1.0,
            "frames": [{"id": "F01"}],
        }

        class FakeArt:
            content = animatic
            content_hash = "0" * 64

        first = synth_wav({"label": "a"}, {"anim": FakeArt()})["__genesis_blob__"]
        second = synth_wav({"label": "a"}, {"anim": FakeArt()})["__genesis_blob__"]
        self.assertEqual(first, second)
        self.assertEqual(sha256(first).hexdigest(), sha256(second).hexdigest())
        with self.assertRaises(ContractError):
            synth_wav({"label": "a"}, {})


class VerticalSliceE2E(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="genesis-vslice-"))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_fixture_slice_passes_with_gates(self):
        report = run_file(
            str(Path(__file__).resolve().parent / "examples" / "intent_media_vertical.json"),
            str(self.tmp / "run.json"),
            str(self.tmp / "arts"),
            str(self.tmp / "arts" / "journal.jsonl"),
        )
        self.assertEqual(report["verdict"], "PASS")
        qc = report["artifacts"]["QC.report"]["content"]
        self.assertEqual(qc["overall"], "PASS")
        self.assertEqual(qc["fail_count"], 0)
        check_ids = {r["check_id"] for r in qc["results"]}
        self.assertIn("QC-VERF-001", check_ids)
        self.assertIn("QC-VERF-002", check_ids)
        self.assertIn("QC-MEDIA-001", check_ids)
        self.assertIn("QC-INTG-001", check_ids)
        media = report["artifacts"]["QC.media"]["content"]
        self.assertTrue(media["passed"])
        self.assertEqual(media["media_type"], "audio/wav")
        self.assertTrue(media["duration_probed"])
        self.assertGreater(media["duration_s"], 0)
        g13 = report["artifacts"]["G13.APPROVE"]["content"]
        g14 = report["artifacts"]["G14.APPROVE"]["content"]
        self.assertEqual((g13["gate_id"], g13["decision"]), ("G13", "APPROVED"))
        self.assertEqual((g14["gate_id"], g14["decision"]), ("G14", "APPROVED"))
        self.assertTrue(g14["evidence_hashes"]["qc_report"])
        animatic = report["artifacts"]["PRE.animatic"]["content"]
        self.assertIsNone(animatic["media"])  # PAUSE boundary respected
        blobs = list((self.tmp / "arts" / "blobs").glob("*/*"))
        self.assertEqual(len(blobs), 1)
        journal = (self.tmp / "arts" / "journal.jsonl").read_text(encoding="utf-8").strip().splitlines()
        kinds = [json.loads(line)["kind"] for line in journal]
        self.assertIn("RUN_FINISHED", kinds)
        # No production tree and no stray files outside the store/report.
        self.assertEqual(
            sorted(p.name for p in self.tmp.iterdir()), ["arts", "run.json"]
        )

    def test_slice_recovers_from_tampered_blob_on_resume(self):
        example = Path(__file__).resolve().parent / "examples" / "intent_media_vertical.json"
        first = run_file(str(example), str(self.tmp / "run1.json"), str(self.tmp / "arts"), str(self.tmp / "arts" / "journal.jsonl"))
        self.assertEqual(first["verdict"], "PASS")
        blobs = list((self.tmp / "arts" / "blobs").glob("*/*"))
        blob = blobs[0]
        blob.write_bytes(b"TAMPERED")
        second = run_file(str(example), str(self.tmp / "run2.json"), str(self.tmp / "arts"), str(self.tmp / "arts" / "journal.jsonl"))
        self.assertEqual(second["verdict"], "PASS")
        resumed_events = [e for e in second["events"] if e["kind"] == "TASK_RESUMED"]
        recomputed = [e for e in second["events"] if e["kind"] == "TASK_ACCEPTED" and e.get("task_id") == "MEDIA.fixture"]
        self.assertTrue(resumed_events)  # JSON tasks restored from store
        self.assertTrue(recomputed)  # tampered blob rejected and re-executed
        self.assertEqual(blobs[0].read_bytes()[0:4], b"RIFF")

    def test_media_qc_detects_tampered_store_bytes(self):
        handlers = _media_qc_handlers(str(self.tmp / "arts"))
        runtime = IntentRuntime(handlers, str(self.tmp / "arts"), str(self.tmp / "journal.jsonl"))
        intent = {
            "schema": "genesis.intent.v1",
            "intent_id": "tamper-probe",
            "objective": "tamper detection",
            "required_outputs": ["qc"],
            "tasks": [
                {"task_id": "anim", "capability": "core.emit", "inputs": {"value": {"kind": "animatic_package", "duration_s": 0.5, "frames": [{"id": "F01", "duration_s": 0.5}], "frame_count": 1, "media": None}}},
                {"task_id": "blob", "capability": "core.synth_wav", "depends_on": ["anim"], "inputs": {"label": "t"}},
                {"task_id": "qc", "capability": "core.media_qc", "depends_on": ["blob"], "acceptance": {"type": "object", "required_keys": ["passed"]}},
            ],
        }
        run = runtime.execute(runtime.from_intent(intent))
        self.assertEqual(run.verdict, "PASS")
        artifact = run.artifacts["blob"]
        blob_path = self.tmp / "arts" / artifact.blob_relpath
        original = blob_path.read_bytes()
        blob_path.write_bytes(original[:-8] + b"\x00" * 8)
        with self.assertRaises(Exception) as ctx:
            handlers["core.media_qc"]({}, {"blob": artifact})
        self.assertIn("integrity", str(ctx.exception))
        blob_path.write_bytes(original)

    def test_media_qc_rejects_declared_media_type_mismatch(self):
        handlers = _media_qc_handlers(str(self.tmp / "arts2"))
        runtime = IntentRuntime(handlers, str(self.tmp / "arts2"), str(self.tmp / "journal2.jsonl"))
        intent = {
            "schema": "genesis.intent.v1",
            "intent_id": "claim-mismatch",
            "objective": "blob type contradicts declared required_media_type",
            "required_outputs": ["qc"],
            "tasks": [
                {"task_id": "anim", "capability": "core.emit", "inputs": {"value": {"kind": "animatic_package", "duration_s": 0.5, "frames": [{"id": "F01", "duration_s": 0.5}], "frame_count": 1, "media": None}}},
                {
                    "task_id": "blob",
                    "capability": "core.emit_blob",
                    "depends_on": ["anim"],
                    "inputs": {"text": "not-a-wav"},
                },
                {
                    "task_id": "qc",
                    "capability": "core.media_qc",
                    "depends_on": ["blob"],
                    "inputs": {"required_media_type": "audio/wav"},
                    "acceptance": {"type": "object", "required_keys": ["passed"]},
                },
            ],
        }
        run = runtime.execute(runtime.from_intent(intent))
        self.assertEqual(run.tasks["qc"].status, "FAILED")
        self.assertIn("required_media_type", run.tasks["qc"].error)
        self.assertEqual(run.verdict, "PARTIAL")

    def test_media_qc_rejects_claimed_duration_mismatch(self):
        """synth_wav meta claims a wrong duration -> verifier must fail closed."""
        handlers = _media_qc_handlers(str(self.tmp / "arts3"))
        runtime = IntentRuntime(handlers, str(self.tmp / "arts3"), str(self.tmp / "journal3.jsonl"))
        intent = {
            "schema": "genesis.intent.v1",
            "intent_id": "duration-mismatch",
            "objective": "producer claims wrong duration",
            "required_outputs": ["qc"],
            "tasks": [
                {"task_id": "anim", "capability": "core.emit", "inputs": {"value": {"kind": "animatic_package", "duration_s": 0.5, "frames": [{"id": "F01", "duration_s": 0.5}], "frame_count": 1, "media": None}}},
                {"task_id": "blob", "capability": "core.synth_wav", "depends_on": ["anim"], "inputs": {"label": "t"}},
                {"task_id": "qc", "capability": "core.media_qc", "depends_on": ["blob"], "acceptance": {"type": "object", "required_keys": ["passed"]}},
            ],
        }
        # Execute until blob accepted, then corrupt the CLAIM (not the bytes):
        run = runtime.execute(runtime.from_intent(intent))
        self.assertEqual(run.verdict, "PASS")
        artifact = run.artifacts["blob"]
        from intent_runtime import Artifact

        fake_claim = dict(artifact.content)
        fake_claim["duration_s"] = 99.0
        tampered_claim = Artifact(
            artifact_id=artifact.artifact_id,
            artifact_type=artifact.artifact_type,
            content=fake_claim,
            content_hash=artifact.content_hash,
            producer_task=artifact.producer_task,
            parents=artifact.parents,
            blob_relpath=artifact.blob_relpath,
            blob_bytes=artifact.blob_bytes,
        )
        with self.assertRaises(Exception) as ctx:
            handlers["core.media_qc"]({}, {"blob": tampered_claim})
        self.assertIn("claimed duration", str(ctx.exception))


class RegistryMediaChecks(unittest.TestCase):
    def setUp(self):
        self.checks = load_qc_registry()["checks"]

    def test_media_asset_size_check(self):
        good = evaluate_artifact({"kind": "media_asset", "size_bytes": 48044}, self.checks)
        bad = evaluate_artifact({"kind": "media_asset", "size_bytes": 0}, self.checks)
        self.assertEqual([r["verdict"] for r in good], ["PASS"])
        self.assertEqual([r["verdict"] for r in bad], ["FAIL"])

    def test_media_qc_report_checks(self):
        rows = evaluate_artifact(
            {
                "kind": "media_qc_report",
                "passed": True,
                "known_signature": True,
                "duration_s": 3.0,
                "duration_probed": True,
            },
            self.checks,
        )
        verdicts = {r["check_id"]: r["verdict"] for r in rows}
        self.assertEqual(verdicts["QC-VERF-001"], "PASS")
        self.assertEqual(verdicts["QC-VERF-002"], "PASS")
        self.assertEqual(verdicts["QC-MEDIA-001"], "PASS")

        skipped = evaluate_artifact(
            {
                "kind": "media_qc_report",
                "passed": True,
                "known_signature": True,
                "duration_s": None,
                "duration_probed": False,
            },
            self.checks,
        )
        verdicts = {r["check_id"]: r["verdict"] for r in skipped}
        self.assertEqual(verdicts["QC-MEDIA-001"], "SKIP")
        self.assertTrue(all(v != "FAIL" for v in verdicts.values()))

    def test_failed_verification_fails_overall(self):
        from qc_capability import _metric_value  # noqa: F401  (existence guard)

        rows = evaluate_artifact(
            {"kind": "media_qc_report", "passed": False, "known_signature": True, "duration_probed": False},
            self.checks,
        )
        verdicts = {r["check_id"]: r["verdict"] for r in rows}
        self.assertEqual(verdicts["QC-VERF-001"], "FAIL")


class GateConsistencyTests(unittest.TestCase):
    def test_gate_fails_closed_when_qc_not_pass(self):
        handlers = builtin_handlers()
        runtime = IntentRuntime(handlers)
        intent = {
            "schema": "genesis.intent.v1",
            "intent_id": "gate-consistency",
            "objective": "gate must not approve failing QC",
            "required_outputs": ["gate"],
            "tasks": [
                {
                    "task_id": "qc",
                    "capability": "core.emit",
                    "inputs": {"value": {"kind": "qc_report", "overall": "FAIL"}},
                },
                {
                    "task_id": "gate",
                    "capability": "core.gate_decide",
                    "depends_on": ["qc"],
                    "inputs": {
                        "gate_id": "G14",
                        "decision": "APPROVED",
                        "evidence_map": {"qc_report": "qc"},
                        "required_evidence": ["qc_report"],
                        "require_qc_pass": ["qc"],
                    },
                },
            ],
        }
        run = runtime.execute(runtime.from_intent(intent))
        self.assertEqual(run.tasks["gate"].status, "FAILED")
        self.assertIn("overall='FAIL'", run.tasks["gate"].error)
        self.assertEqual(run.verdict, "PARTIAL")

    def test_gate_allows_passing_qc(self):
        handlers = builtin_handlers()
        runtime = IntentRuntime(handlers)
        intent = {
            "schema": "genesis.intent.v1",
            "intent_id": "gate-consistency-ok",
            "objective": "gate approves passing QC",
            "required_outputs": ["gate"],
            "tasks": [
                {
                    "task_id": "qc",
                    "capability": "core.emit",
                    "inputs": {"value": {"kind": "qc_report", "overall": "PASS"}},
                },
                {
                    "task_id": "gate",
                    "capability": "core.gate_decide",
                    "depends_on": ["qc"],
                    "inputs": {
                        "gate_id": "G14",
                        "decision": "APPROVED",
                        "evidence_map": {"qc_report": "qc"},
                        "required_evidence": ["qc_report"],
                        "require_qc_pass": ["qc"],
                    },
                },
            ],
        }
        run = runtime.execute(runtime.from_intent(intent))
        self.assertEqual(run.verdict, "PASS")
        self.assertEqual(run.artifacts["gate"].content["decision"], "APPROVED")


if __name__ == "__main__":
    unittest.main()
