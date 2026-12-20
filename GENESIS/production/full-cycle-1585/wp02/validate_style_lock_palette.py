#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Fail-closed palette audit for the WP02 G04 Style-lock board.

The 12 season colors and the explicitly declared character colors are read from
SL-07 in the board itself. Other colors are accepted only when they are a
brightness-only derivative (same chromaticity, each channel within ±15%).
No third-party dependencies.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

HEX_TOKEN = re.compile(r"#[0-9A-Fa-f]+")
HEX6 = re.compile(r"^#[0-9A-Fa-f]{6}$")


def _colors(text: str) -> list[str]:
    return [token.upper() for token in HEX_TOKEN.findall(text)]


def _is_brightness_derivative(candidate: str, base: str) -> bool:
    c = [int(candidate[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(base[i:i + 2], 16) for i in (1, 3, 5)]
    ratios: list[float] = []
    for cv, bv in zip(c, b):
        if bv == 0:
            if cv != 0:
                return False
            continue
        ratios.append(cv / bv)
    return bool(ratios) and all(0.85 <= ratio <= 1.15 for ratio in ratios) and (
        max(ratios) - min(ratios) <= 0.025
    )


def audit_palette(board: dict[str, Any]) -> dict[str, Any]:
    artifacts = board.get("artifacts")
    if not isinstance(artifacts, list):
        return {"ok": False, "errors": ["artifacts must be an array"],
                "palette_count": 0, "artifacts_checked": 0, "colors_checked": 0,
                "unexpected": [], "malformed": []}

    palette_artifacts = [
        a for a in artifacts if isinstance(a, dict) and a.get("id") == "SL-07"
    ]
    errors: list[str] = []
    if len(palette_artifacts) != 1:
        return {"ok": False, "errors": ["exactly one SL-07 palette artifact is required"],
                "palette_count": 0, "artifacts_checked": len(artifacts), "colors_checked": 0,
                "unexpected": [], "malformed": []}

    features = palette_artifacts[0].get("key_features", [])
    base_line = next((f for f in features if isinstance(f, str) and f.startswith("12 цветов:")), "")
    character_line = next(
        (f for f in features if isinstance(f, str) and f.startswith("персонажные цвета")),
        "",
    )
    base_text = base_line.split("символика", 1)[0]
    base_palette = _colors(base_text)
    character_palette = _colors(character_line)

    if len(base_palette) != 12:
        errors.append(f"SL-07 must declare exactly 12 base colors; found {len(base_palette)}")
    if len(set(base_palette)) != len(base_palette):
        errors.append("SL-07 base palette contains duplicate colors")
    if not character_line:
        errors.append("SL-07 must explicitly declare character-derived colors")

    allowed = set(base_palette) | set(character_palette)
    unexpected: list[dict[str, str]] = []
    malformed: list[dict[str, str]] = []
    colors_checked = 0

    for artifact in artifacts:
        if not isinstance(artifact, dict):
            errors.append("artifact entry must be an object")
            continue
        artifact_id = str(artifact.get("id", "<missing-id>"))
        for feature in artifact.get("key_features", []):
            if not isinstance(feature, str):
                continue
            for raw in HEX_TOKEN.findall(feature):
                colors_checked += 1
                color = raw.upper()
                if not HEX6.fullmatch(raw):
                    malformed.append({"artifact": artifact_id, "color": raw})
                    continue
                if color in allowed:
                    continue
                if any(_is_brightness_derivative(color, base) for base in base_palette):
                    continue
                unexpected.append({"artifact": artifact_id, "color": color})

    if malformed:
        errors.append(f"{len(malformed)} malformed hex color token(s)")
    if unexpected:
        errors.append(f"{len(unexpected)} color(s) outside the approved palette")

    return {
        "ok": not errors,
        "errors": errors,
        "palette_count": len(base_palette),
        "character_color_count": len(character_palette),
        "artifacts_checked": len(artifacts),
        "colors_checked": colors_checked,
        "unexpected": unexpected,
        "malformed": malformed,
    }


def main() -> int:
    default = Path(__file__).parent / "data/evidence/style_lock_board_v0.5.json"
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else default
    try:
        board = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(json.dumps({"ok": False, "errors": [str(exc)]}, ensure_ascii=False))
        return 2
    result = audit_palette(board)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
