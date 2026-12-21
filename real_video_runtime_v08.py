#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GENESIS v0.8 adapter for the existing APO real_video_engine.

The production engine remains the authority for art/assembly/mix/package/VERIFY.
This adapter makes that already-existing executable a capability of runtime_v06;
it does not reimplement or silently weaken production gates.

Fail-closed evidence binding (GENESIS v0.10): a check opens the gate only when
it carries BOTH a PASS verdict and its measured values. A verdict without a
measurement is missing evidence — and missing evidence can never become an
accepted artifact (same principle as the v0.7.2 forged-QA fix).
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Sequence

from media_adapters_v07 import BinaryArtifactStore


class ProductionRejected(RuntimeError):
    """Raised when the production engine completes but its own VERIFY fails."""


class RealVideoEngineWorker:
    """Execute the existing episode engine and publish its verified outputs.

    Required runtime input: {"config_path": "/approved/project/episodes/x.json"}.
    The config and engine must both live under project_root. The worker runs the
    engine's complete master path (art -> assemble/mix -> package -> verify).
    """

    VERSION = "real-video-engine-runtime-v08.2"

    def __init__(
        self,
        script_path: str | Path,
        project_root: str | Path,
        store: BinaryArtifactStore,
        *,
        python: str = sys.executable,
        mode: str = "master",
        timeout_seconds: int = 7200,
        command_prefix: Sequence[str] = (),
    ):
        self.project_root = Path(project_root).resolve()
        self.script_path = Path(script_path).resolve()
        self.store = store
        self.python = python
        self.mode = mode
        self.timeout_seconds = timeout_seconds
        self.command_prefix = tuple(command_prefix)
        if self.mode != "master":
            raise ValueError("runtime release worker currently accepts master mode only")
        if timeout_seconds <= 0:
            raise ValueError("timeout_seconds must be positive")
        self._inside(self.script_path, "engine script")

    def _inside(self, path: Path, label: str) -> Path:
        resolved = path.resolve()
        if resolved != self.project_root and self.project_root not in resolved.parents:
            raise ValueError(f"{label} must remain inside project_root")
        return resolved

    @staticmethod
    def _measured(value) -> bool:
        """True only for a real measurement: booleans and unparseable strings are not evidence."""
        if isinstance(value, bool):
            return False
        try:
            float(value)
        except (TypeError, ValueError):
            return False
        return True

    @staticmethod
    def _verify_pass(report: dict) -> tuple[bool, list[str]]:
        checks = report.get("checks")
        if not isinstance(checks, dict):
            return False, ["VERIFY report has no checks object"]
        failures: list[str] = []
        duration = checks.get("duration")
        if not isinstance(duration, dict) or duration.get("ok") is not True:
            failures.append("duration check did not PASS")
        elif not (RealVideoEngineWorker._measured(duration.get("duration_s"))
                  and RealVideoEngineWorker._measured(duration.get("target_s"))):
            failures.append("duration check carries no measured evidence")
        frames = checks.get("frames")
        if not isinstance(frames, dict):
            failures.append("frame QC evidence is missing")
        else:
            if frames.get("ok_blank") is not True:
                failures.append("blank-frame check did not PASS")
            if frames.get("ok_flash") is not True:
                failures.append("luma/flash check did not PASS")
            if not RealVideoEngineWorker._measured(frames.get("blank_pct")):
                failures.append("blank-frame check carries no measured evidence")
            sampled = frames.get("sampled")
            if not isinstance(sampled, int) or isinstance(sampled, bool) or sampled < 1:
                failures.append("frame QC sampled no frames")
        if checks.get("audio_stream") is not True:
            failures.append("audio stream check did not PASS")
        loudness = checks.get("loudness")
        if not isinstance(loudness, dict) or loudness.get("ok") is not True:
            failures.append("loudness check did not PASS")
        elif not RealVideoEngineWorker._measured(loudness.get("input_i")):
            failures.append("loudness check carries no measured evidence")
        return not failures, failures

    def __call__(self, inputs: dict) -> dict:
        if not isinstance(inputs, dict):
            raise TypeError("production worker inputs must be an object")
        raw_config = inputs.get("config_path")
        if not isinstance(raw_config, str) or not raw_config.strip():
            raise ValueError("config_path is required")
        config_path = self._inside(Path(raw_config), "episode config")
        if not config_path.is_file():
            raise FileNotFoundError(f"episode config not found: {config_path}")
        config = json.loads(config_path.read_text(encoding="utf-8"))
        episode_dir = config.get("episode_dir")
        if not isinstance(episode_dir, str) or not episode_dir or Path(episode_dir).name != episode_dir:
            raise ValueError("episode_dir must be a safe single directory name")

        command = [
            self.python, str(self.script_path), str(config_path),
            "--stage", "all", "--mode", self.mode,
        ]
        command = [*self.command_prefix, *command]
        completed = subprocess.run(
            command, cwd=str(self.project_root), capture_output=True, text=True,
            timeout=self.timeout_seconds, check=False,
        )
        if completed.returncode:
            raise RuntimeError(
                f"real_video_engine failed ({completed.returncode}): "
                f"{completed.stderr[-4000:]}\n{completed.stdout[-2000:]}"
            )

        release_dir = self.project_root / "assets" / "release" / episode_dir
        master = self._inside(release_dir / "ep002_master_16x9_v1.mp4", "master output")
        qc_report = self._inside(
            release_dir / "qc" / "ep002_master_16x9_v1_verify.json", "VERIFY report"
        )
        if not master.is_file() or master.stat().st_size == 0:
            raise RuntimeError("production engine did not create a non-empty master video")
        if not qc_report.is_file():
            raise RuntimeError("production engine did not create its VERIFY report")
        report = json.loads(qc_report.read_text(encoding="utf-8"))
        passed, failures = self._verify_pass(report)
        if not passed:
            raise ProductionRejected("; ".join(failures))

        video_descriptor = self.store.put_file(
            master, artifact_type="video/master", producer=self.VERSION,
            inputs={"episode_config_sha256": __import__("hashlib").sha256(
                config_path.read_bytes()
            ).hexdigest()},
            media_type="video/mp4",
        )
        report_descriptor = self.store.put_file(
            qc_report, artifact_type="production/verify-report",
            producer=self.VERSION, inputs={"master_video": video_descriptor["artifact_id"]},
            media_type="application/json",
        )
        return {
            "master_video": video_descriptor,
            "production_verify": report_descriptor,
            "production_status": "PASS",
            "episode_dir": episode_dir,
            "engine_version": self.VERSION,
        }


def register_production_worker(registry, script_path: str | Path,
                               project_root: str | Path,
                               store: BinaryArtifactStore, **kwargs) -> str:
    """Register the production capability without modifying existing workers."""
    worker = RealVideoEngineWorker(script_path, project_root, store, **kwargs)
    registry.register("production.episode.render_verify", worker, version=worker.VERSION)
    return worker.VERSION
