import hashlib
import sys
from pathlib import Path

import pytest

ENGINE_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ENGINE_ROOT))

from scripts.build_evidence_manifest import INPUTS, OUTPUTS, build_manifest


def test_manifest_hashes_all_required_inputs_and_outputs(tmp_path):
    for index, rel in enumerate(INPUTS + OUTPUTS):
        path = tmp_path / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(f"fixture-{index}".encode("utf-8"))

    manifest = build_manifest(tmp_path, {
        "commit_sha": "abc123",
        "run_id": "42",
        "actor": "ci",
        "workflow": "GENESIS production engine",
        "test_result": "PASS",
    })

    assert manifest["schema"] == "genesis-ci-evidence-manifest"
    assert manifest["execution"]["commit_sha"] == "abc123"
    assert manifest["execution"]["test_result"] == "PASS"
    assert set(manifest["inputs"]) == set(INPUTS)
    assert set(manifest["outputs"]) == set(OUTPUTS)

    first = tmp_path / INPUTS[0]
    expected = hashlib.sha256(first.read_bytes()).hexdigest()
    assert manifest["inputs"][INPUTS[0]]["sha256"] == expected


def test_manifest_fails_when_required_input_is_missing(tmp_path):
    with pytest.raises(FileNotFoundError, match="required evidence input missing"):
        build_manifest(tmp_path, {"test_result": "PASS"})


def test_manifest_fails_when_runtime_output_is_missing(tmp_path):
    for rel in INPUTS:
        path = tmp_path / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("fixture", encoding="utf-8")
    with pytest.raises(FileNotFoundError, match="required runtime output missing"):
        build_manifest(tmp_path, {"test_result": "PASS"})
