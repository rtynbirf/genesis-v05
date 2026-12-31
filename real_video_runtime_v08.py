#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GENESIS v0.8 production-engine workers for the existing Intent -> Release runtime.

The existing genesis_pipeline_v07 owns the durable Run Manifest and Final
Artifact Gate. This module contributes real production render, independent
final-master QA and package workers; it does not create a second manifest
format or a parallel runtime.

Fail-closed evidence binding (GENESIS v0.11): a check opens the gate only when
it carries BOTH a PASS verdict and its measured values. A verdict without a
measurement is missing evidence — and missing evidence can never become an
accepted artifact (same principle as the v0.7.2 forged-QA fix).
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import subprocess
import sys
from pathlib import Path
from typing import Sequence

from media_adapters_v07 import BinaryArtifactStore, verify_media


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


class ProductionRejected(RuntimeError):
    """Raised when the production engine or independent QA fails closed."""


class RealVideoEngineWorker:
    """Execute ART -> ASSEMBLE -> VERIFY; publish only the verified master."""

    VERSION = "real-video-engine-runtime-v08.3"

    def __init__(
        self,
        script_path: str | Path,
        project_root: str | Path,
        store: BinaryArtifactStore,
        *,
        python: str = sys.executable,
        mode: str = "master",
        timeout_seconds: int = 14400,
        command_prefix: Sequence[str] = (),
    ):
        self.project_root = Path(project_root).resolve()
        self.script_path = Path(script_path).resolve()
        self.store = store
        self.python = python
        self.mode = mode
        self.timeout_seconds = timeout_seconds
        self.command_prefix = tuple(command_prefix)
        self.engine_sha256 = _sha256(self.script_path) if self.script_path.is_file() else None
        if self.mode != "master":
            raise ValueError("production release worker accepts master mode only")
        if timeout_seconds <= 0:
            raise ValueError("timeout_seconds must be positive")
        self._inside(self.script_path, "engine script")
        if not self.script_path.is_file():
            raise FileNotFoundError(f"engine script not found: {self.script_path}")

    def _inside(self, path: Path, label: str) -> Path:
        resolved = path.resolve()
        if resolved != self.project_root and self.project_root not in resolved.parents:
            raise ValueError(f"{label} must remain inside project_root")
        return resolved

    def _assert_sources_unchanged(self, config_path: Path, config_sha256: str) -> None:
        # A source disappearing between stages is an integrity failure too. Keep
        # filesystem errors inside the production rejection contract so callers
        # cannot mistake a vanished source for an ordinary worker crash.
        try:
            engine_digest = _sha256(self.script_path)
        except OSError as exc:
            raise ProductionRejected(
                "production engine script became unavailable during execution"
            ) from exc
        if engine_digest != self.engine_sha256:
            raise ProductionRejected("production engine script changed during execution")
        try:
            config_digest = _sha256(config_path)
        except OSError as exc:
            raise ProductionRejected(
                "episode config became unavailable during execution"
            ) from exc
        if config_digest != config_sha256:
            raise ProductionRejected("episode config changed during execution")

    @staticmethod
    def _measurement(value) -> float | None:
        """Return a finite numeric measurement; bools, strings, NaN and infinity are not evidence."""
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            return None
        try:
            measured = float(value)
        except (OverflowError, ValueError):
            return None
        return measured if math.isfinite(measured) else None

    @staticmethod
    def _verify_pass(report: dict) -> tuple[bool, list[str]]:
        checks = report.get("checks")
        if not isinstance(checks, dict):
            return False, ["VERIFY report has no checks object"]
        failures: list[str] = []
        duration = checks.get("duration")
        if not isinstance(duration, dict) or duration.get("ok") is not True:
            failures.append("duration check did not PASS")
        else:
            duration_s = RealVideoEngineWorker._measurement(duration.get("duration_s"))
            target_s = RealVideoEngineWorker._measurement(duration.get("target_s"))
            if duration_s is None or target_s is None:
                failures.append("duration check carries no measured evidence")
            elif duration_s <= 0 or target_s <= 0:
                failures.append("duration measurements must be positive")
        frames = checks.get("frames")
        if not isinstance(frames, dict):
            failures.append("frame QC evidence is missing")
        else:
            if frames.get("ok_blank") is not True:
                failures.append("blank-frame check did not PASS")
            if frames.get("ok_flash") is not True:
                failures.append("luma/flash check did not PASS")
            blank_pct = RealVideoEngineWorker._measurement(frames.get("blank_pct"))
            if blank_pct is None:
                failures.append("blank-frame check carries no measured evidence")
            elif not 0.0 <= blank_pct <= 100.0:
                failures.append("blank-frame percentage is outside 0..100")
            sampled = frames.get("sampled")
            if not isinstance(sampled, int) or isinstance(sampled, bool) or sampled < 1:
                failures.append("no frames were sampled")
        if checks.get("audio_stream") is not True:
            failures.append("audio stream check did not PASS")
        loudness = checks.get("loudness")
        if not isinstance(loudness, dict) or loudness.get("ok") is not True:
            failures.append("loudness check did not PASS")
        elif (
            RealVideoEngineWorker._measurement(loudness.get("input_i")) is None
            or RealVideoEngineWorker._measurement(loudness.get("input_tp")) is None
        ):
            failures.append("loudness check carries incomplete or non-finite measured evidence")
        if report.get("status") != "PASS":
            failures.append("engine verdict is not PASS")
        return not failures, failures

    def _run_stage(self, config_path: Path, stage: str) -> None:
        command = [
            *self.command_prefix, self.python, str(self.script_path), str(config_path),
            "--stage", stage, "--mode", self.mode,
        ]
        try:
            completed = subprocess.run(
                command, cwd=str(self.project_root), capture_output=True, text=True,
                timeout=self.timeout_seconds, check=False,
            )
        except subprocess.TimeoutExpired:
            raise RuntimeError(
                f"real_video_engine stage={stage} timed out after {self.timeout_seconds}s; "
                "captured output omitted"
            ) from None
        stdout_bytes = len((completed.stdout or "").encode("utf-8"))
        stderr_bytes = len((completed.stderr or "").encode("utf-8"))
        if completed.returncode:
            raise RuntimeError(
                f"real_video_engine stage={stage} failed (exit={completed.returncode}, "
                f"stdout_bytes={stdout_bytes}, stderr_bytes={stderr_bytes}); "
                "raw output omitted to protect prompts and credentials"
            )

    def __call__(self, inputs: dict) -> dict:
        if not isinstance(inputs, dict):
            raise TypeError("production worker inputs must be an object")
        raw_config = inputs.get("config_path")
        if not isinstance(raw_config, str) or not raw_config.strip():
            raise ValueError("config_path is required")
        config_path = self._inside(Path(raw_config), "episode config")
        if not config_path.is_file():
            raise FileNotFoundError(f"episode config not found: {config_path}")
        config_sha256 = _sha256(config_path)
        self._assert_sources_unchanged(config_path, config_sha256)
        config = json.loads(config_path.read_text(encoding="utf-8"))
        episode_dir = config.get("episode_dir")
        if not isinstance(episode_dir, str) or not episode_dir or Path(episode_dir).name != episode_dir:
            raise ValueError("episode_dir must be a safe single directory name")

        # Do not call --stage all: independent Runtime QA must pass before PACKAGE.
        for stage in ("art", "assemble", "verify"):
            self._assert_sources_unchanged(config_path, config_sha256)
            self._run_stage(config_path, stage)
            self._assert_sources_unchanged(config_path, config_sha256)

        episode_no = config.get("episode_no", 2)
        if not isinstance(episode_no, int) or isinstance(episode_no, bool) or episode_no < 1:
            raise ValueError("episode_no must be a positive integer")
        master_name = config.get("master_filename", f"ep{episode_no:03d}_master_16x9_v1.mp4")
        if not isinstance(master_name, str) or Path(master_name).name != master_name or not master_name.endswith(".mp4"):
            raise ValueError("master_filename must be a safe .mp4 filename")
        release_dir = self.project_root / "assets" / "release" / episode_dir
        master = self._inside(release_dir / master_name, "master output")
        qc_report = self._inside(
            release_dir / "qc" / f"{Path(master_name).stem}_verify.json", "VERIFY report"
        )
        if not master.is_file() or master.stat().st_size == 0:
            raise RuntimeError("production engine did not create a non-empty master video")
        if not qc_report.is_file():
            raise RuntimeError("production engine did not create its VERIFY report")
        report = json.loads(qc_report.read_text(encoding="utf-8"))
        passed, failures = self._verify_pass(report)
        actual_sha = _sha256(master)
        if report.get("master_sha256") != actual_sha:
            failures.append("VERIFY report SHA-256 does not match final master")
        if report.get("master_size_bytes") != master.stat().st_size:
            failures.append("VERIFY report size does not match final master")
        if not passed or failures:
            raise ProductionRejected("; ".join(failures))

        video_descriptor = self.store.put_file(
            master, artifact_type="video/master",
            producer=f"{self.VERSION}+{self.engine_sha256[:16]}",
            inputs={
                "episode_config_sha256": config_sha256,
                "engine_script_sha256": self.engine_sha256,
            },
            media_type="video/mp4",
        )
        report_descriptor = self.store.put_file(
            qc_report, artifact_type="production/verify-report",
            producer=self.VERSION, inputs={"video": video_descriptor["artifact_id"]},
            media_type="application/json",
        )
        return {"video": video_descriptor, "production_verify": report_descriptor}


class FinalMasterQAWorker:
    """Independently probe the exact immutable master that Runtime may release."""

    VERSION = "real-video-final-master-qa-v1"

    def __init__(
        self, store: BinaryArtifactStore, *, ffprobe: str = "ffprobe",
        min_duration: float = 1.0, require_audio: bool = True,
    ):
        self.store = store
        self.ffprobe = ffprobe
        self.min_duration = min_duration
        self.require_audio = require_audio

    def __call__(self, inputs: dict) -> dict:
        video = inputs.get("video")
        evidence = inputs.get("production_verify")
        video_path = self.store.resolve(video)
        report_path = self.store.resolve(evidence)
        engine_report = json.loads(report_path.read_text(encoding="utf-8"))
        actual_sha = _sha256(video_path)
        same_master = (
            engine_report.get("status") == "PASS"
            and engine_report.get("master_sha256") == actual_sha
            and engine_report.get("master_size_bytes") == video_path.stat().st_size
            and video.get("sha256") == actual_sha
        )
        independent = verify_media(
            video_path, ffprobe=self.ffprobe, require_video=True,
            require_audio=self.require_audio, min_duration=self.min_duration,
        )
        failures = []
        if not same_master:
            failures.append("engine VERIFY evidence does not attest the exact stored master")
        if independent.get("status") != "PASS":
            failures.extend(independent.get("failures", ["independent ffprobe QA failed"]))
        return {"media_qa": {
            "schema": "GENESIS-FINAL-MASTER-QA-1",
            "status": "PASS" if not failures else "FAIL",
            "artifact_id": video.get("artifact_id"),
            "sha256": actual_sha,
            "size_bytes": video_path.stat().st_size,
            "production_verify_artifact_id": evidence.get("artifact_id"),
            "engine_status": engine_report.get("status"),
            "independent_ffprobe": independent,
            "failures": failures,
        }}


class RealVideoPackageWorker:
    """Run derivative packaging only after independent QA attests the same master."""

    VERSION = "real-video-package-runtime-v1"

    def __init__(
        self, script_path: str | Path, project_root: str | Path,
        config_path: str | Path, *, python: str = sys.executable,
        timeout_seconds: int = 3600, command_prefix: Sequence[str] = (),
    ):
        self.script_path = Path(script_path).resolve()
        self.project_root = Path(project_root).resolve()
        self.config_path = Path(config_path).resolve()
        self.python = python
        self.timeout_seconds = timeout_seconds
        self.command_prefix = tuple(command_prefix)
        self.engine_sha256 = _sha256(self.script_path) if self.script_path.is_file() else None
        for path, label in ((self.script_path, "engine script"), (self.config_path, "episode config")):
            if path != self.project_root and self.project_root not in path.parents:
                raise ValueError(f"{label} must remain inside project_root")
        if self.engine_sha256 is None:
            raise FileNotFoundError(f"engine script not found: {self.script_path}")
        if not self.config_path.is_file():
            raise FileNotFoundError(f"episode config not found: {self.config_path}")
        self.config_sha256 = _sha256(self.config_path)

    def _assert_sources_unchanged(self, config_sha256: str) -> None:
        try:
            engine_digest = _sha256(self.script_path)
        except OSError as exc:
            raise ProductionRejected(
                "production engine script became unavailable during packaging"
            ) from exc
        if engine_digest != self.engine_sha256:
            raise ProductionRejected("production engine script changed during packaging")
        try:
            config_digest = _sha256(self.config_path)
        except OSError as exc:
            raise ProductionRejected(
                "episode config became unavailable during packaging"
            ) from exc
        if config_digest != config_sha256:
            raise ProductionRejected("episode config changed during packaging")

    def __call__(self, inputs: dict) -> dict:
        if not isinstance(inputs, dict):
            raise TypeError("package worker inputs must be an object")
        video = inputs.get("video")
        qa = inputs.get("media_qa")
        if not isinstance(video, dict):
            raise ProductionRejected("package blocked: verified master descriptor is missing")
        if not isinstance(qa, dict) or qa.get("status") != "PASS":
            raise ProductionRejected("package blocked: independent final-master QA must be PASS")
        config_sha256 = self.config_sha256
        self._assert_sources_unchanged(config_sha256)
        video_path = Path(self.project_root / "assets/release")
        config = json.loads(self.config_path.read_text(encoding="utf-8"))
        episode_dir = config.get("episode_dir")
        if not isinstance(episode_dir, str) or not episode_dir or Path(episode_dir).name != episode_dir:
            raise ValueError("episode_dir must be a safe single directory name")
        episode_no = config.get("episode_no", 2)
        if not isinstance(episode_no, int) or isinstance(episode_no, bool) or episode_no < 1:
            raise ValueError("episode_no must be a positive integer")
        master_name = config.get("master_filename", f"ep{episode_no:03d}_master_16x9_v1.mp4")
        if not isinstance(master_name, str) or Path(master_name).name != master_name or not master_name.endswith(".mp4"):
            raise ValueError("master_filename must be a safe .mp4 filename")
        master = video_path / episode_dir / master_name
        before = _sha256(master)
        if (before != qa.get("sha256") or before != video.get("sha256")
                or qa.get("artifact_id") != video.get("artifact_id")
                or master.stat().st_size != qa.get("size_bytes")):
            raise ProductionRejected("package blocked: QA evidence is not bound to the exact master")

        qc_dir = master.parent / "qc"
        qc_dir.mkdir(parents=True, exist_ok=True)
        sidecar = qc_dir / "runtime_final_master_qa.json"
        temp_sidecar = sidecar.with_suffix(".json.tmp")
        temp_sidecar.write_text(
            json.dumps(qa, ensure_ascii=False, sort_keys=True, indent=2) + "\n",
            encoding="utf-8",
        )
        os.replace(temp_sidecar, sidecar)

        command = [
            *self.command_prefix, self.python, str(self.script_path), str(self.config_path),
            "--stage", "package", "--mode", "master",
        ]
        self._assert_sources_unchanged(config_sha256)
        try:
            completed = subprocess.run(
                command, cwd=str(self.project_root), capture_output=True, text=True,
                timeout=self.timeout_seconds, check=False,
            )
        except subprocess.TimeoutExpired:
            raise RuntimeError(
                f"real_video_engine package timed out after {self.timeout_seconds}s; "
                "captured output omitted"
            ) from None
        self._assert_sources_unchanged(config_sha256)
        stdout_bytes = len((completed.stdout or "").encode("utf-8"))
        stderr_bytes = len((completed.stderr or "").encode("utf-8"))
        if completed.returncode:
            raise RuntimeError(
                f"real_video_engine package failed (exit={completed.returncode}, "
                f"stdout_bytes={stdout_bytes}, stderr_bytes={stderr_bytes}); "
                "raw output omitted to protect prompts and credentials"
            )
        after = _sha256(master)
        if after != before:
            raise ProductionRejected("package stage mutated the verified master")
        return {"package_report": {
            "schema": "GENESIS-VIDEO-PACKAGE-1",
            "status": "PASS",
            "master_sha256": after,
            "engine_script_sha256": self.engine_sha256,
            "stdout_bytes": stdout_bytes,
            "stderr_bytes": stderr_bytes,
        }}


def register_production_worker(registry, script_path: str | Path,
                               project_root: str | Path,
                               store: BinaryArtifactStore, **kwargs) -> str:
    """Backward-compatible registration of the real renderer capability."""
    worker = RealVideoEngineWorker(script_path, project_root, store, **kwargs)
    registry.register("production.episode.render_verify", worker, version=worker.VERSION)
    return worker.VERSION


def production_worker_overrides(
    script_path: str | Path,
    project_root: str | Path,
    config_path: str | Path,
    store: BinaryArtifactStore,
    *,
    python: str = sys.executable,
    ffprobe: str = "ffprobe",
    timeout_seconds: int = 14400,
) -> dict:
    """Return all three real workers for genesis_pipeline_v07.run_pipeline()."""
    render = RealVideoEngineWorker(
        script_path, project_root, store, python=python,
        timeout_seconds=timeout_seconds,
    )
    qa = FinalMasterQAWorker(store, ffprobe=ffprobe)
    package = RealVideoPackageWorker(
        script_path, project_root, config_path, python=python,
        timeout_seconds=min(timeout_seconds, 3600),
    )
    return {
        "production.episode.render_verify": (
            render, f"{render.VERSION}+engine-sha256:{render.engine_sha256[:16]}"
        ),
        "production.episode.final_qa": (qa, f"{qa.VERSION}+ffprobe:{Path(ffprobe).name}"),
        "production.episode.package": (
            package, f"{package.VERSION}+engine-sha256:{package.engine_sha256[:16]}"
        ),
    }


def build_real_video_manifest(
    *,
    intent_id: str,
    objective: str,
    project_root: str | Path,
    config_path: str | Path,
    script_path: str | Path,
    state_dir: str | Path,
    release_dir: str | Path,
    approval_evidence: Sequence[str] = (),
    ffprobe: str = "ffprobe",
    python: str = sys.executable,
    timeout_seconds: int = 14400,
) -> dict:
    """Build the existing v0.7 pipeline manifest for one governed real episode run."""
    root = Path(project_root).resolve()
    config = Path(config_path).resolve()
    if config != root and root not in config.parents:
        raise ValueError("episode config must remain inside project_root")
    if not config.is_file():
        raise FileNotFoundError(f"episode config not found: {config}")
    script = Path(script_path).resolve()
    if script != root and root not in script.parents:
        raise ValueError("engine script must remain inside project_root")
    if not script.is_file():
        raise FileNotFoundError(f"engine script not found: {script}")
    episode_contract = json.loads(config.read_text(encoding="utf-8"))
    episode_dir = episode_contract.get("episode_dir")
    if not isinstance(episode_dir, str) or not episode_dir or Path(episode_dir).name != episode_dir:
        raise ValueError("episode_dir must be a safe single directory name")
    if not intent_id.strip() or not objective.strip():
        raise ValueError("intent_id and objective are required")
    state = Path(state_dir).resolve()
    release = Path(release_dir).resolve()
    return {
        "intent": {
            "intent_id": intent_id,
            "objective": objective,
            "required_outputs": ["video", "media_qa", "package_report"],
            "constraints": {"initial_artifacts": ["config_path"], "max_parallel": 1},
            "required_approvals": ["approved_screenplay", "production_authorization"],
            "acceptance_criteria": {
                "media_qa": {
                    "type": "object",
                    "required_keys": ["status", "artifact_id", "sha256", "size_bytes"],
                    "field_equals": {"status": "PASS"},
                },
                "package_report": {
                    "type": "object",
                    "required_keys": ["status", "master_sha256"],
                    "field_equals": {"status": "PASS"},
                },
            },
        },
        "processes": [
            {
                "process_id": "render_episode_master",
                "requires": ["config_path"],
                "produces": ["video", "production_verify"],
                "capability": "production.episode.render_verify",
                "resources": ["production-engine"],
            },
            {
                "process_id": "independent_final_master_qa",
                "requires": ["video", "production_verify"],
                "produces": ["media_qa"],
                "capability": "production.episode.final_qa",
                "resources": ["media-qa"],
            },
            {
                "process_id": "package_verified_episode",
                "requires": ["video", "media_qa"],
                "produces": ["package_report"],
                "capability": "production.episode.package",
                "resources": ["production-engine"],
            },
        ],
        "initial_artifacts": {"config_path": str(config)},
        "providers": {
            "ffprobe": ffprobe,
            "production_engine": {
                "script_sha256": _sha256(script),
                "episode_config_sha256": _sha256(config),
                "python": python,
                "mode": "master",
                "timeout_seconds": timeout_seconds,
                "episode_no": episode_contract.get("episode_no", 2),
                "master_filename": episode_contract.get(
                    "master_filename",
                    f"ep{episode_contract.get('episode_no', 2):03d}_master_16x9_v1.mp4",
                ),
            },
        },
        "approval_evidence": list(approval_evidence),
        "paths": {
            "binary_store": str(state / "binary"),
            "runtime_state": str(state / "runtime"),
            "journal": str(state / "events.jsonl"),
            "release_dir": str(release),
        },
    }


def run_real_video_production(
    *,
    intent_id: str,
    objective: str,
    script_path: str | Path,
    project_root: str | Path,
    config_path: str | Path,
    state_dir: str | Path,
    release_dir: str | Path,
    approval_evidence: Sequence[str] = (),
    python: str = sys.executable,
    ffprobe: str = "ffprobe",
) -> dict:
    """Execute one governed real-engine run through the existing release pipeline.

    Missing screenplay or production authorization evidence yields a durable
    BLOCKED Run Manifest; it never silently bypasses the project's PAUSED gate.
    """
    from genesis_pipeline_v07 import run_pipeline

    manifest = build_real_video_manifest(
        intent_id=intent_id, objective=objective, project_root=project_root,
        config_path=config_path, script_path=script_path,
        state_dir=state_dir, release_dir=release_dir,
        approval_evidence=approval_evidence, ffprobe=ffprobe,
        python=python,
    )
    store = BinaryArtifactStore(manifest["paths"]["binary_store"])
    overrides = production_worker_overrides(
        script_path, project_root, config_path, store,
        python=python, ffprobe=ffprobe,
    )
    return run_pipeline(manifest, worker_overrides=overrides)
