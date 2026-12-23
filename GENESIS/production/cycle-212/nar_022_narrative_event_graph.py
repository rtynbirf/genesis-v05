#!/usr/bin/env python3
"""NAR-022: Narrative Event Ledger (executable research module).

Implements the narrative layer of the GENESIS 3.1 Film State Graph:
the causal ledger where every story event carries

    PRECONDITION(s_k) AND ACTION(u_k)  =>  POSTCONDITION(s_{k+1})

and every dramatic relation between events is typed, evidenced and acyclic.
Derived from the AAPS research dossier NAR-022 (Narrative Intelligence &
Story Architecture) and the GENESIS 3.1 technical specification §3.4.

Guarantees:
- entities, events and links are validated against explicit contracts;
- causal relations (causes, enables, prevents, pays_off, depends_on)
  require evidence: temporal sequence alone never proves causality;
- the causal+ordering graph must be acyclic (narrative time cannot loop
  through a causal cycle);
- state_change and consequence events must declare postconditions;
- no event may both precede and be caused by the same event pair
  inconsistently (contradicts links must connect distinct endpoints);
- state-space continuity (wave 2, 2026-12-22): every precondition state
  of an event must be either declared as an initial state or produced by
  a postcondition of an earlier linked event. This is the GOAP model of
  practical planning (Orkin 2005, "Three States and a Plan: The A.I. of
  F.E.A.R."): plans are validated as paths through a state space, so an
  unsatisfied precondition is a broken plan. Uncovered preconditions are
  reported as warnings (state continuity gaps) — the automated analogue
  of the lost-object defect class in the review canary matrix.

The module compiles and validates; it never invents story content and
never approves the ledger: a named review is required.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import date
from pathlib import Path

RESEARCH_REF = "AAPS/research/NAR-022_narrative_intelligence_story_architecture.md"
LEDGER_VERSION = "1.1.0"

ENTITY_TYPES = ("character", "object", "place", "organization")
EVENT_TYPES = ("event", "action", "decision", "revelation", "state_change",
               "dramatic_beat", "consequence")
RELATIONS = ("causes", "enables", "prevents", "motivates", "reveals",
             "contradicts", "precedes", "pays_off", "depends_on")
CAUSAL_RELATIONS = ("causes", "enables", "prevents", "pays_off", "depends_on")
ORDER_RELATIONS = ("causes", "precedes", "depends_on")
# Links through which a source event can establish states for its target
# (GOAP effect propagation): ordering + state-producing causal links.
PRODUCING_RELATIONS = ("causes", "enables", "precedes", "pays_off", "depends_on")

INPUT_FIELDS = {
    "project_id",
    "concept_ref",
    "version",
    "compiled_by",
    "compiled_on",
    "entities",
    "events",
    "links",
    "human_review",
}
OPTIONAL_FIELDS = {
    "initial_states",
}


def _req(value: object, key: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{key}: non-empty string required")
    return value.strip()


def _sha256(value: object) -> str:
    payload = json.dumps(value, ensure_ascii=False, sort_keys=True,
                         separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def _string_list(value: object, key: str) -> list[str]:
    if not isinstance(value, list) or any(not isinstance(x, str) or not x.strip() for x in value):
        raise ValueError(f"{key} must be a list of non-empty strings")
    return [x.strip() for x in value]


def _validate_entities(data: dict) -> dict[str, dict]:
    entities = data["entities"]
    if not isinstance(entities, list) or not entities:
        raise ValueError("at least one entity is required")
    normalized: dict[str, dict] = {}
    for i, entity in enumerate(entities):
        if not isinstance(entity, dict):
            raise ValueError(f"entities[{i}] must be an object")
        for key in ("entity_id", "entity_type", "name"):
            if key not in entity:
                raise ValueError(f"entities[{i}].{key} is required")
        eid = _req(entity["entity_id"], f"entities[{i}].entity_id")
        if eid in normalized:
            raise ValueError(f"duplicate entity_id {eid}")
        etype = entity["entity_type"]
        if etype not in ENTITY_TYPES:
            raise ValueError(f"entities[{i}].entity_type must be one of {list(ENTITY_TYPES)}")
        normalized[eid] = {
            "entity_id": eid,
            "entity_type": etype,
            "name": _req(entity["name"], f"entities[{i}].name"),
        }
    return normalized


def _validate_events(data: dict, entity_ids: set[str]) -> dict[str, dict]:
    events = data["events"]
    if not isinstance(events, list) or not events:
        raise ValueError("at least one event is required")
    normalized: dict[str, dict] = {}
    for i, event in enumerate(events):
        if not isinstance(event, dict):
            raise ValueError(f"events[{i}] must be an object")
        for key in ("event_id", "event_type", "description", "precondition_states",
                    "action", "postcondition_states", "participants", "evidence_refs"):
            if key not in event:
                raise ValueError(f"events[{i}].{key} is required")
        eid = _req(event["event_id"], f"events[{i}].event_id")
        if eid in normalized:
            raise ValueError(f"duplicate event_id {eid}")
        etype = event["event_type"]
        if etype not in EVENT_TYPES:
            raise ValueError(f"events[{i}].event_type must be one of {list(EVENT_TYPES)}")
        pre = _string_list(event["precondition_states"], f"events[{i}].precondition_states")
        action = _req(event["action"], f"events[{i}].action")
        post = _string_list(event["postcondition_states"], f"events[{i}].postcondition_states")
        if etype in ("state_change", "consequence") and not post:
            raise ValueError(f"events[{i}]: {etype} events must declare postconditions")
        participants = _string_list(event["participants"], f"events[{i}].participants")
        unknown = [p for p in participants if p not in entity_ids]
        if unknown:
            raise ValueError(f"events[{i}] references unknown entities {unknown}")
        refs = _string_list(event["evidence_refs"], f"events[{i}].evidence_refs")
        if not refs:
            raise ValueError(f"events[{i}].evidence_refs must be non-empty")
        normalized[eid] = {
            "event_id": eid,
            "event_type": etype,
            "description": _req(event["description"], f"events[{i}].description"),
            "precondition_states": pre,
            "action": action,
            "postcondition_states": post,
            "participants": participants,
            "evidence_refs": refs,
        }
    return normalized


def _validate_links(data: dict, event_ids: set[str]) -> list[dict]:
    links = data["links"]
    if not isinstance(links, list):
        raise ValueError("links must be a list")
    normalized: list[dict] = []
    seen: set[str] = set()
    for i, link in enumerate(links):
        if not isinstance(link, dict):
            raise ValueError(f"links[{i}] must be an object")
        for key in ("link_id", "source", "target", "relation", "evidence_refs"):
            if key not in link:
                raise ValueError(f"links[{i}].{key} is required")
        lid = _req(link["link_id"], f"links[{i}].link_id")
        if lid in seen:
            raise ValueError(f"duplicate link_id {lid}")
        seen.add(lid)
        source = _req(link["source"], f"links[{i}].source")
        target = _req(link["target"], f"links[{i}].target")
        for endpoint, key in ((source, "source"), (target, "target")):
            if endpoint not in event_ids:
                raise ValueError(f"links[{i}].{key} references unknown event {endpoint}")
        relation = link["relation"]
        if relation not in RELATIONS:
            raise ValueError(f"links[{i}].relation must be one of {list(RELATIONS)}")
        if relation == "contradicts" and source == target:
            raise ValueError(f"links[{i}]: contradicts must connect distinct events")
        refs = _string_list(link["evidence_refs"], f"links[{i}].evidence_refs")
        if relation in CAUSAL_RELATIONS and not refs:
            raise ValueError(f"links[{i}]: causal relation {relation} requires evidence; "
                             "temporal sequence alone never proves causality")
        normalized.append({
            "link_id": lid,
            "source": source,
            "target": target,
            "relation": relation,
            "evidence_refs": refs,
        })
    return sorted(normalized, key=lambda x: x["link_id"])


def _check_acyclic(links: list[dict]) -> list[str]:
    """Errors for cycles in the causal/ordering subgraph."""
    adjacency: dict[str, list[str]] = {}
    for link in links:
        if link["relation"] in ORDER_RELATIONS:
            adjacency.setdefault(link["source"], []).append(link["target"])
    WHITE, GRAY, BLACK = 0, 1, 2
    color: dict[str, int] = {node: WHITE for node in adjacency}
    errors: list[str] = []

    def visit(node: str, path: list[str]) -> None:
        color[node] = GRAY
        for nxt in adjacency.get(node, ()):
            if color.get(nxt, WHITE) == GRAY:
                cycle = " -> ".join(path + [node, nxt])
                errors.append(f"causal/ordering cycle detected: {cycle}")
            elif color.get(nxt, WHITE) == WHITE:
                visit(nxt, path + [node])
        color[node] = BLACK

    for node in list(adjacency):
        if color.get(node, WHITE) == WHITE:
            visit(node, [])
    return errors


def compile_narrative_event_graph(data: dict) -> dict:
    """Compile the Narrative Event Ledger for an approved concept."""
    if not isinstance(data, dict):
        raise ValueError("input must be an object")
    allowed = INPUT_FIELDS | OPTIONAL_FIELDS
    unknown = set(data) - allowed
    if unknown:
        raise ValueError(f"unknown input fields {sorted(unknown)}")
    missing = INPUT_FIELDS - set(data)
    if missing:
        raise ValueError(f"missing input fields {sorted(missing)}")

    concept_ref = data["concept_ref"]
    if not isinstance(concept_ref, dict) \
            or not isinstance(concept_ref.get("concept_id"), str) \
            or not concept_ref["concept_id"].strip() \
            or not isinstance(concept_ref.get("concept_package_ref"), str) \
            or not concept_ref["concept_package_ref"].strip():
        raise ValueError("concept_ref must carry concept_id and concept_package_ref "
                         "(the approved GEN-PROD-069 package hash)")

    compiled_on = _req(data["compiled_on"], "compiled_on")
    try:
        date.fromisoformat(compiled_on)
    except ValueError:
        raise ValueError("compiled_on must be a real ISO date YYYY-MM-DD") from None

    entities = _validate_entities(data)
    events = _validate_events(data, set(entities))
    links = _validate_links(data, set(events))
    initial_states = []
    if data.get("initial_states") is not None:
        initial_states = _string_list(data["initial_states"], "initial_states")

    errors = _check_acyclic(links)
    warnings: list[str] = []
    linked_events = {l["source"] for l in links} | {l["target"] for l in links}
    orphans = sorted(set(events) - linked_events)
    if orphans:
        warnings.append(f"events without any narrative relation: {orphans}")
    ledger_without_causes = sorted(
        eid for eid, ev in events.items()
        if not any(l["target"] == eid and l["relation"] == "causes" for l in links))
    if ledger_without_causes and len(events) > 1:
        warnings.append(f"events with no incoming causes link: {ledger_without_causes}")

    # State-space continuity (GOAP): every precondition must be produced
    # by an earlier linked postcondition or declared as an initial state.
    gaps: list[str] = []
    for eid in sorted(events):
        producers: set[str] = set()
        for link in links:
            if link["target"] == eid and link["relation"] in PRODUCING_RELATIONS:
                producers |= set(events[link["source"]]["postcondition_states"])
        for state in events[eid]["precondition_states"]:
            if state not in initial_states and state not in producers:
                gaps.append(f"{eid}: precondition '{state}' is neither an initial "
                            "state nor produced by a linked earlier event")
    if gaps:
        warnings.append("state continuity gaps: " + "; ".join(gaps))

    human_review = data["human_review"]
    if not isinstance(human_review, dict):
        raise ValueError("human_review must be an object")
    status = human_review.get("status", "not_reviewed")
    if status not in ("not_reviewed", "approved", "revise"):
        raise ValueError("human_review.status must be not_reviewed, approved or revise")
    if status == "approved" and (not isinstance(human_review.get("reviewer_id"), str)
                                 or not human_review["reviewer_id"].strip()
                                 or not isinstance(human_review.get("decision_ref"), str)
                                 or not human_review["decision_ref"].strip()):
        raise ValueError("approved review requires reviewer_id and decision_ref")

    result = {
        "module_id": "NAR-022",
        "research_ref": RESEARCH_REF,
        "ledger_version": LEDGER_VERSION,
        "project_id": _req(data["project_id"], "project_id"),
        "concept_ref": {
            "concept_id": concept_ref["concept_id"].strip(),
            "concept_package_ref": concept_ref["concept_package_ref"].strip(),
        },
        "version": _req(data["version"], "version"),
        "compiled_by": _req(data["compiled_by"], "compiled_by"),
        "compiled_on": compiled_on,
        "initial_states": initial_states,
        "entities": [entities[k] for k in sorted(entities)],
        "events": [events[k] for k in sorted(events)],
        "links": links,
        "counts": {"entities": len(entities), "events": len(events), "links": len(links)},
        "errors": sorted(errors),
        "warnings": warnings,
        "human_review": {
            "status": status,
            **{k: human_review[k] for k in human_review if k != "status"},
        },
        "status": "IMPLEMENTED" if status == "approved" and not errors else
                  ("VALIDATION_ERRORS" if errors else "HUMAN_APPROVAL_REQUIRED"),
        "guardrails": [
            "Causal relations require evidence: temporal sequence alone never proves causality.",
            "The causal/ordering subgraph must be acyclic.",
            "Every event follows PRECONDITION AND ACTION => POSTCONDITION.",
            "Every precondition is checked for state-space continuity (GOAP, Orkin 2005): uncovered preconditions are reported as warnings, not silently accepted.",
            "The module compiles and validates; it never invents story content.",
        ],
    }
    result["nar_ledger_sha256"] = _sha256(result)
    return result


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("-o", "--output", type=Path)
    args = parser.parse_args(argv)
    try:
        out = json.dumps(compile_narrative_event_graph(
            json.loads(args.input.read_text(encoding="utf-8"))),
            ensure_ascii=False, indent=2) + "\n"
        if args.output:
            args.output.write_text(out, encoding="utf-8")
        else:
            sys.stdout.write(out)
        return 0
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print("NAR-022 ERROR:", exc, file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
