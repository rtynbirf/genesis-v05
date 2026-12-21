#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GENESIS v0.9 — worker implementations for distributed tests and demos.

`build_registry(store_root)` is loaded by the worker CLI
(`python3 distributed_v09.py --module distributed_fixtures_v09`) in every
subprocess, so each OS process registers its own callable workers.

Two fixture families exist:

- JSON workers (`fixture.a`, `fixture.b`, `fixture.fail`) prove queue,
  lease and release semantics without external binaries.
- Media workers (`media.video.render`, `media.qa.visual`) are registered
  only when GENESIS_FIXTURE_FFMPEG=1: rendering uses ffmpeg testsrc2 and
  QA is the independent pixel-statistical witness of visual_qa_v09.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from runtime_v06 import WorkerRegistry  # noqa: E402


def fixture_worker_a(inputs: dict) -> dict:
    story = str(inputs.get("story", ""))
    scenes = len(story.split()) if story.strip() else 3
    return {"x1": {"scenes": scenes, "kind": "layout"}}


def fixture_worker_b(inputs: dict) -> dict:
    x1 = inputs.get("x1")
    x2 = inputs.get("x2")
    if not isinstance(x1, dict) or not isinstance(x2, dict):
        raise ValueError("fixture.b requires x1 and x2 objects")
    return {"final": {"mixed": [x1["kind"], x2["kind"]],
                      "scenes": x1["scenes"]}}


def fixture_worker_x2(inputs: dict) -> dict:
    return {"x2": {"kind": "color", "pass": True}}


def fixture_worker_fail(inputs: dict) -> dict:
    raise RuntimeError("fixture.fail is designed to fail for recovery tests")


def _ffmpeg_video_command() -> list[str]:
    return [
        "ffmpeg", "-y", "-v", "error",
        "-f", "lavfi", "-i", "testsrc2=size=64x48:rate=8:duration=1",
        "-pix_fmt", "yuv420p", "{output}",
    ]


def build_registry(store_root: str) -> WorkerRegistry:
    registry = WorkerRegistry()
    registry.register("fixture.a", fixture_worker_a, version="fixture-a-v1")
    registry.register("fixture.b", fixture_worker_b, version="fixture-b-v1")
    registry.register("fixture.x2", fixture_worker_x2, version="fixture-x2-v1")
    registry.register("fixture.fail", fixture_worker_fail, version="fixture-fail-v1")

    if os.environ.get("GENESIS_FIXTURE_FFMPEG") == "1":
        from media_adapters_v07 import BinaryArtifactStore, CommandMediaWorker
        from visual_qa_v09 import VisualMediaQAWorker

        store = BinaryArtifactStore(Path(store_root) / "binary")
        registry.register(
            "media.video.render",
            CommandMediaWorker(
                _ffmpeg_video_command(), store,
                output_name="video", artifact_type="video",
                producer="fixture-video-provider",
            ),
            version="fixture-ffmpeg-v1",
        )
        registry.register(
            "media.qa.visual",
            VisualMediaQAWorker(store),
            version="pixel-statistical-v1",
        )
    return registry


if __name__ == "__main__":
    print(sorted(build_registry(".").capabilities))
