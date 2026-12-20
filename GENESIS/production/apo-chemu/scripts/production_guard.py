#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fail-closed production pause guard shared by every video-engine invocation.

Only an explicit project_status=ACTIVE authorizes production work. Missing,
malformed, or unknown status blocks execution. This guard does not change the
pipeline or any creative artifact.
"""
from __future__ import annotations

import json
from pathlib import Path


def ensure_production_active(pipeline_path: str | Path) -> None:
    path = Path(pipeline_path)
    if not path.is_file():
        raise RuntimeError(f"production state file is missing: {path}")
    try:
        state = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise RuntimeError(f"production state cannot be verified: {exc}") from exc
    status = state.get("project_status") if isinstance(state, dict) else None
    if status != "ACTIVE":
        raise RuntimeError(
            f"project_status={status!r}; explicit ACTIVE status is required "
            "before ART/MIX/ASSEMBLE/PACKAGE/VERIFY can run"
        )
