#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GENESIS v0.8 bridge: execute the existing APO real_video_engine as runtime workers.

The production engine remains the owner of editorial/visual rules. This adapter
only translates runtime inputs into a bounded CLI invocation and publishes
verified output files into the immutable binary artifact store.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Callable

from media_adapters_v07 import BinaryArtifactStore


CAPABILITY_PREFIX = "production.real_video_engine"
ENGINE_STAGES = {"art", "mix", "assemble", "package", "verify"}
ENGINE_MODES = {"animatic", "master"}


class RealVideoEngineWorker:
    """Runtime-compatible adapter for one explicit real_video_engine stage."""

    def __init__(
        self,
        script_path: str | Path,
        store: BinaryArtifactStore,
        *,
        stage: str,
        mode: str = "master",
        python: str = sys.executable,
        timeout_seconds: int = 7200,
        extra_args: tuple[str, ...] = (),
    ):
        self.script = Path(script_path).resolve()
        self.store = store
        if stage not in ENGINE_STAGES:
            raise ValueError(f"unsupported production stage: {stage}")
        if mode not in ENGINE_MODES:
            raise ValueError(f"unsupported production mode: {mode}")
        if timeout_seconds <= 0:
            raise ValueError("timeout_seconds must be positive")
        if not self.script.is_file():
            raise FileNotFoundError(self.script)
        if not python:
            raise ValueError("python executable is required")
        self.stage, self.mode = stage, mode
        self.python, self.timeout_seconds = python, timeout_seconds
        self.extra_args = tuple(extra_args)
        self.apo_root = self.script.parent.parent.resolve()
        self.capability = f"{CAPABILITY_PREFIX}.{stage}"
        self.version = "real-video-engine-bridge-v08"

    def _outputs(self, episode_dir: str, config: dict) -> list[tuple[str, Path, str]]:
        video_dir = self.apo_root / "assets" / "video" / episode_dir
        release_dir = self.apo_root / "assets" / "release" / episode_dir
        if self.stage == "art":
            manifest = video_dir / "art" / "art_manifest.json"
            return [("art_manifest", manifest, "application/json")]
        if self.stage == "mix":
            path = (self.apo_root / "assets" / "audio" / episode_dir /
                    f"{episode_dir}_animatic_audio_v1.wav") if self.mode == "animatic" else (
                    release_dir / "ep002_final_mix_v1.wav")
            return [("audio_mix", path, "audio/wav")]
        if self.stage == "assemble":
            path = video_dir / "animatic_scratch_v1.mp4" if self.mode == "animatic" else (
                release_dir / "ep002_master_16x9_v1.mp4")
            return [("assembled_video", path, "video/mp4")]
        if self.stage == "verify":
            stem = "animatic_scratch_v1" if self.mode == "animatic" else "ep002_master_16x9_v1"
            return [("verification_report", release_dir / "qc" / f"{stem}_verify.json",
                     "application/json")]
        # package() returns multiple named assets; collect only files produced for this episode.
        candidates = [
            ("captions", self.apo_root / "assets" / "subtitles" / episode_dir /
             "ep002_captions_ru_v1.srt", "application/x-subrip"),
            ("thumbnail", release_dir / str(config.get("thumb", {}).get("file", "thumbnail.png")), "image/png"),
            ("short_hook", release_dir / "ep002_shorts_9x16_hook_v1.mp4", "video/mp4"),
            ("short_discovery", release_dir / "ep002_shorts_9x16_discovery_v1.mp4", "video/mp4"),
            ("short_full", release_dir / "ep002_shorts_9x16_full_v1.mp4", "video/mp4"),
        ]
        return candidates

    def __call__(self, inputs: dict) -> dict:
        if not isinstance(inputs, dict):
            raise TypeError("production worker inputs must be an object")
        config = inputs.get("config")
        if not isinstance(config, dict):
            raise ValueError("input 'config' must be an episode configuration object")
        episode_dir = str(config.get("episode_dir", ""))
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}", episode_dir):
            raise ValueError("config.episode_dir must be a safe episode identifier")
        if self.stage == "package" and self.mode != "master":
            raise ValueError("package stage is available only in master mode")

        # Keep the temporary config beside the engine so its APO-relative paths
        # and the engine's existing path semantics remain unchanged.
        fd = None
        temp_path = None
        try:
            import os
            fd, name = tempfile.mkstemp(prefix=".genesis-runtime-", suffix=".json",
                                        dir=str(self.script.parent))
            temp_path = Path(name)
            with os.fdopen(fd, "w", encoding="utf-8") as stream:
                fd = None
                json.dump(config, stream, ensure_ascii=False, sort_keys=True)
                stream.write("\n")
            command = [self.python, str(self.script), str(temp_path),
                       "--stage", self.stage, "--mode", self.mode]
            if inputs.get("force") is True:
                command.append("--force")
            command.extend(self.extra_args)
            completed = subprocess.run(
                command, cwd=str(self.apo_root), capture_output=True, text=True,
                timeout=self.timeout_seconds, check=False,
            )
            if completed.returncode:
                raise RuntimeError(
                    f"real_video_engine stage={self.stage} failed "
                    f"({completed.returncode}): {completed.stderr[-4000:]}"
                )
        finally:
            if fd is not None:
                import os
                os.close(fd)
            if temp_path is not None:
                temp_path.unlink(missing_ok=True)

        published = {}
        for name, path, media_type in self._outputs(episode_dir, config):
            if not path.is_file() or path.stat().st_size == 0:
                raise RuntimeError(f"engine exited successfully but required output is missing: {path}")
            if name == "verification_report":
                report = json.loads(path.read_text(encoding="utf-8"))
                checks = report.get("checks")
                if not isinstance(checks, dict) or not checks:
                    raise RuntimeError("production VERIFY report has no check evidence")
                failed = []
                unchecked = []

                def inspect_check(path: str, value) -> None:
                    if isinstance(value, bool):
                        if value is False:
                            failed.append(path)
                        return
                    if isinstance(value, dict):
                        verdicts = [
                            (key, item) for key, item in value.items()
                            if key == "ok" or key.startswith("ok_")
                        ]
                        if not verdicts:
                            unchecked.append(path)
                            return
                        for key, verdict in verdicts:
                            if verdict is not True:
                                failed.append(f"{path}.{key}")
                        return
                    unchecked.append(path)

                for key, value in checks.items():
                    inspect_check(key, value)
                if unchecked:
                    raise RuntimeError(
                        "production VERIFY contains checks without explicit verdicts: "
                        + ", ".join(unchecked)
                    )
                if failed:
                    raise RuntimeError(
                        f"production VERIFY failed checks: {', '.join(failed)}"
                    )
            published[name] = self.store.put_file(
                path, artifact_type=name, producer=self.capability,
                inputs={k: str(v) for k, v in inputs.get("parent_artifacts", {}).items()},
                media_type=media_type,
            )
        if not published:
            raise RuntimeError(f"stage {self.stage} produced no publishable artifacts")
        return {
            "outputs": published,
            "stage": self.stage,
            "mode": self.mode,
            "episode_dir": episode_dir,
            "stdout_tail": completed.stdout[-2000:],
            "stderr_tail": completed.stderr[-2000:],
        }


def register_real_video_engine_workers(
    registry,
    store: BinaryArtifactStore,
    script_path: str | Path,
    *,
    modes: tuple[str, ...] = ("master", "animatic"),
    timeout_seconds: int = 7200,
) -> dict[str, RealVideoEngineWorker]:
    """Register stage/mode workers; no provider is enabled implicitly."""
    registered = {}
    for stage in sorted(ENGINE_STAGES):
        allowed_modes = ("master",) if stage == "package" else modes
        for mode in allowed_modes:
            worker = RealVideoEngineWorker(
                script_path, store, stage=stage, mode=mode,
                timeout_seconds=timeout_seconds,
            )
            capability = f"{worker.capability}.{mode}"
            registry.register(capability, worker, version=worker.version)
            registered[capability] = worker
    return registered
