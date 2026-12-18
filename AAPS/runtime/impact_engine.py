#!/usr/bin/env python3
"""Impact-Based Recalculation skeleton for AAPS Visual Contour."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
GRAPH_PATH = ROOT / "impact_graph.json"


def load_graph() -> dict[str, list[str]]:
    data = json.loads(GRAPH_PATH.read_text(encoding="utf-8"))
    out: dict[str, list[str]] = {}
    for edge in data.get("edges", []):
        out[edge["from"]] = list(edge.get("to", []))
    return out


def collect_downstream(changed: str, graph: dict[str, list[str]]) -> list[str]:
    seen: set[str] = set()
    stack = [changed]
    order: list[str] = []
    while stack:
        node = stack.pop()
        for nxt in graph.get(node, []):
            if nxt not in seen:
                seen.add(nxt)
                order.append(nxt)
                stack.append(nxt)
    return order


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print("usage: impact_engine.py <CYCLE_ID> [...]")
        return 2
    graph = load_graph()
    dirty: list[str] = []
    for cycle in argv[1:]:
        down = collect_downstream(cycle, graph)
        print(f"{cycle} -> {down}")
        dirty.extend(down)
    # unique preserve order
    uniq = list(dict.fromkeys(dirty))
    print(f"DIRTY {json.dumps(uniq)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
