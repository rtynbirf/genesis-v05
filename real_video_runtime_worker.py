#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Runtime adapters for the repository real_video_engine.py.

The engine is invoked as a trusted argv command (never through a shell). The
master is content-addressed only after the engine VERIFY stage passes.
A separate Runtime worker then independently probes that exact stored master.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from typing import Any

from media_adapters_v07 import BinaryArtifactStore, verify_media
from planner_v06 import ProcessCatalog, ProcessSpec


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


class RealVideoEngineWorker:
    """Execute ART -> ASSEMBLE -> VERIFY and publish the verified master."""

    def __init__(
        self, store: BinaryArtifactStore, *, engine_script: str | Path,
        episode_config: str | Path, python_executable: str = sys.executable,
        timeout_seconds: int = 14400,
        master_filename: str = "ep002_master_16x9_v1.mp4",
    ):
        self.store = store
        self.engine_script = Path(engine_script).resolve()
        self.episode_config = Path(episode_config).resolve()
        self.python_executable = python_executable
        self.timeout_seconds = timeout_seconds
        self.master_filename = master_filename
        if not self.engine_script.is_file() or not self.episode_config.is_file():
            raise FileNotFoundError("real video engine and episode config must exist")
        if timeout_seconds <= 0:
            raise ValueError("timeout_seconds must be positive")

    def _paths(self):
        cfg = json.loads(self.episode_config.read_text(encoding="utf-8"))
        episode_dir = cfg.get("episode_dir")
        if not isinstance(episode_dir, str) or not episode_dir:
            raise ValueError("episode config must declare episode_dir")
        apo_root = self.engine_script.parent.parent
        master = apo_root / "assets/release" / episode_dir / self.master_filename
        report = apo_root / "assets/release" / episode_dir / "qc" / f"{Path(self.master_filename).stem}_verify.json"
        return apo_root, master, report

    def _run_stage(self, stage: str, apo_root: Path) -> None:
        command = [
            self.python_executable, str(self.engine_script),
            str(self.episode_config), "--stage", stage, "--mode", "master",
        ]
        completed = subprocess.run(
            command, cwd=str(apo_root), capture_output=True, text=True,
            timeout=self.timeout_seconds, check=False,
        )
        if completed.returncode:
            raise RuntimeError(
                f"real_video_engine stage={stage} failed ({completed.returncode}): "
                f"{completed.stderr[-4000:]}"
            )

    def __call__(self, inputs: dict[str, Any]) -> dict[str, Any]:
        if not isinstance(inputs, dict):
            raise TypeError("real video worker inputs must be an object")
        apo_root, master, report_path = self._paths()
        # Explicit stages prevent the legacy all path from packaging before QA.
        for stage in ("art", "assemble", "verify"):
            self._run_stage(stage, apo_root)
        if not master.is_file() or master.stat().st_size == 0:
            raise RuntimeError("real video engine did not produce a non-empty master")
        if not report_path.is_file():
            raise RuntimeError("real video engine did not produce its VERIFY report")
        report = json.loads(report_path.read_text(encoding="utf-8"))
        actual_sha = _sha256(master)
        if report.get("status") != "PASS":
            raise RuntimeError(f"real video engine VERIFY is not PASS: {report.get('status')!r}")
        if report.get("master_sha256") != actual_sha:
            raise RuntimeError("VERIFY evidence does not describe the exact final master bytes")
        if report.get("master_size_bytes") != master.stat().st_size:
            raise RuntimeError("VERIFY evidence master size does not match final master")
        input_ids = {
            key: value.get("artifact_id")
            for key, value in inputs.items()
            if isinstance(value, dict) and isinstance(value.get("artifact_id"), str)
        }
        master_descriptor = self.store.put_file(
            master, artifact_type="video/master", producer="real_video_engine",
            inputs=input_ids, media_type="video/mp4",
        )
        qa_descriptor = self.store.put_file(
            report_path, artifact_type="qa/engine-report", producer="real_video_engine.verify",
            inputs={"master_video": master_descriptor["artifact_id"]},
            media_type="application/json",
        )
        return {"master_video": master_descriptor, "engine_qa": qa_descriptor}


class FinalMasterQAWorker:
    """Independently verify the same immutable master bytes referenced by engine QA."""

    def __init__(
        self, store: BinaryArtifactStore, *, ffprobe: str = "ffprobe",
        min_duration: float = 1.0, require_audio: bool = True,
    ):
        self.store = store
        self.ffprobe = ffprobe
        self.min_duration = min_duration
        self.require_audio = require_audio

    def __call__(self, inputs: dict[str, Any]) -> dict[str, Any]:
        master = inputs.get("master_video")
        evidence = inputs.get("engine_qa")
        master_path = self.store.resolve(master)
        evidence_path = self.store.resolve(evidence)
        engine_report = json.loads(evidence_path.read_text(encoding="utf-8"))
        actual_sha = _sha256(master_path)
        same_file = (
            engine_report.get("status") == "PASS"
            and engine_report.get("master_sha256") == actual_sha
            and engine_report.get("master_size_bytes") == master_path.stat().st_size
        )
        independent = verify_media(
            master_path, ffprobe=self.ffprobe, require_video=True,
            require_audio=self.require_audio, min_duration=self.min_duration,
        )
        failures = []
        if not same_file:
            failures.append("engine QA evidence does not bind to exact master bytes")
        if independent.get("status") != "PASS":
            failures.extend(independent.get("failures", ["independent ffprobe QA failed"]))
        return {
            "media_qa": {
                "schema": "GENESIS-FINAL-MASTER-QA-1",
                "status": "PASS" if not failures else "FAIL",
                "master_artifact_id": master.get("artifact_id"),
                "master_sha256": actual_sha,
                "master_size_bytes": master_path.stat().st_size,
                "engine_evidence_artifact_id": evidence.get("artifact_id"),
                "engine_status": engine_report.get("status"),
                "independent_ffprobe": independent,
                "failures": failures,
            },
            # The final artifact is the same immutable descriptor that was checked.
            "final_artifact": master,
        }


class RealVideoPackageWorker:
    """Package derivatives only after independent Runtime QA accepted the master."""

    def __init__(
        self, *, engine_script: str | Path, episode_config: str | Path,
        python_executable: str = sys.executable, timeout_seconds: int = 3600,
        master_filename: str = "ep002_master_16x9_v1.mp4",
    ):
        self.engine_script = Path(engine_script).resolve()
        self.episode_config = Path(episode_config).resolve()
        self.python_executable = python_executable
        self.timeout_seconds = timeout_seconds
        self.master_filename = master_filename

    def __call__(self, inputs: dict[str, Any]) -> dict[str, Any]:
        qa = inputs.get("media_qa")
        if not isinstance(qa, dict) or qa.get("status") != "PASS":
            raise RuntimeError("package blocked: final master QA must be PASS")
        cfg = json.loads(self.episode_config.read_text(encoding="utf-8"))
        apo_root = self.engine_script.parent.parent
        master = apo_root / "assets/release" / cfg["episode_dir"] / self.master_filename
        before = _sha256(master)
        if (before != qa.get("master_sha256")
                or qa.get("status") != "PASS"
                or qa.get("master_size_bytes") != master.stat().st_size):
            raise RuntimeError("package blocked: master changed after independent QA")
        qa_sidecar = master.parent / "qc" / "runtime_final_master_qa.json"
        qa_sidecar.parent.mkdir(parents=True, exist_ok=True)
        qa_payload = json.dumps(qa, ensure_ascii=False, sort_keys=True, indent=2) + "\\n"
        temp_sidecar = qa_sidecar.with_suffix(".json.tmp")
        temp_sidecar.write_text(qa_payload, encoding="utf-8")
        os.replace(temp_sidecar, qa_sidecar)
        command = [
            self.python_executable, str(self.engine_script),
            str(self.episode_config), "--stage", "package", "--mode", "master",
        ]
        completed = subprocess.run(
            command, cwd=str(apo_root), capture_output=True, text=True,
            timeout=self.timeout_seconds, check=False,
        )
        if completed.returncode:
            raise RuntimeError(f"package stage failed: {completed.stderr[-4000:]}")
        after = _sha256(master)
        if before != after:
            raise RuntimeError("package stage mutated the verified master")
        return {"package_report": {
            "schema": "GENESIS-VIDEO-PACKAGE-1", "status": "PASS",
            "master_sha256": after, "stdout": completed.stdout[-4000:],
        }}


def register_real_video_workers(
    registry, store: BinaryArtifactStore, *, engine_script: str | Path,
    episode_config: str | Path, python_executable: str = sys.executable,
    ffprobe: str = "ffprobe",
) -> dict[str, str]:
    """Register real production and final-master QA capabilities explicitly."""
    registry.register(
        "media.video.real_engine",
        RealVideoEngineWorker(
            store, engine_script=engine_script, episode_config=episode_config,
            python_executable=python_executable,
        ),
        version="real-video-engine-1.0.0-runtime-1",
    )
    registry.register(
        "media.qa.final_master", FinalMasterQAWorker(store, ffprobe=ffprobe),
        version="final-master-qa-1",
    )
    registry.register(
        "media.video.package",
        RealVideoPackageWorker(
            engine_script=engine_script, episode_config=episode_config,
            python_executable=python_executable,
        ),
        version="real-video-package-1",
    )
    return {
        "media.video.real_engine": "real-video-engine-1.0.0-runtime-1",
        "media.qa.final_master": "final-master-qa-1",
        "media.video.package": "real-video-package-1",
    }



def register_real_video_processes(catalog: ProcessCatalog) -> dict[str, str]:
    """Add the real engine -> independent QA -> optional package processes to ontology."""
    catalog.upsert(
        ProcessSpec(
            process_id="render_real_video_master",
            requires=(),
            produces=("master_video", "engine_qa"),
            capability="media.video.real_engine",
            cost=10.0,
            risk=0.25,
            resources=("video-renderer",),
        ),
        reason="Connect the existing real_video_engine.py as the executable master renderer.",
    )
    catalog.upsert(
        ProcessSpec(
            process_id="independent_final_master_qa",
            requires=("master_video", "engine_qa"),
            produces=("media_qa", "final_artifact"),
            capability="media.qa.final_master",
            cost=1.0,
            risk=0.05,
            resources=("media-qa",),
        ),
        reason="Require independent verification of the exact immutable final master.",
    )
    catalog.upsert(
        ProcessSpec(
            process_id="package_verified_video",
            requires=("media_qa",),
            produces=("package_report",),
            capability="media.video.package",
            cost=1.0,
            risk=0.05,
            resources=("video-package",),
        ),
        reason="Permit derivative packaging only after independent final-master PASS.",
    )
    return {
        "render_real_video_master": "media.video.real_engine",
        "independent_final_master_qa": "media.qa.final_master",
        "package_verified_video": "media.video.package",
    }



def register_real_video_runtime(
    catalog: ProcessCatalog,
    registry,
    store: BinaryArtifactStore,
    *,
    engine_script: str | Path,
    episode_config: str | Path,
    python_executable: str = sys.executable,
    ffprobe: str = "ffprobe",
) -> dict[str, dict[str, str]]:
    """One-call registration of workers and their process ontology."""
    workers = register_real_video_workers(
        registry, store, engine_script=engine_script,
        episode_config=episode_config, python_executable=python_executable,
        ffprobe=ffprobe,
    )
    processes = register_real_video_processes(catalog)
    return {"workers": workers, "processes": processes}



def make_real_video_intent(intent_id: str, objective: str) -> dict:
    """Build the minimal governed intent for a verified master.

    Both approvals are explicit evidence tokens: a screenplay approval and a
    production authorization. The current project freeze is therefore enforced
    by Runtime rather than being bypassed by direct worker registration.
    """
    if not intent_id.strip() or not objective.strip():
        raise ValueError("intent_id and objective are required")
    return {
        "intent_id": intent_id,
        "objective": objective,
        "required_outputs": ["final_artifact"],
        "required_approvals": ["approved_screenplay", "production_authorization"],
        "acceptance_criteria": {
            "media_qa": {
                "type": "object",
                "required_keys": ["status", "master_sha256", "master_size_bytes"],
                "field_equals": {"status": "PASS"},
            }
        },
    }
