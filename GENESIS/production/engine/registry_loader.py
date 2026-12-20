"""Load and validate the authoritative 1,585-item GENESIS catalog.

The source catalog defines identities and ownership, not a complete execution DAG.
This loader therefore preserves every source item as NOT_STARTED and leaves scheduling
disabled until explicit, evidence-backed dependency contracts are supplied.
"""
from __future__ import annotations

from dataclasses import dataclass
import json
import re
from typing import Any

from GENESIS.production.engine.production_queue import ProductionQueue, Status, WorkItem


_ITEM_LINE = re.compile(r"^\s*(\d{1,4})\.\s+(.+?)\s*$")


@dataclass(frozen=True)
class Catalog:
    schema_version: str
    source_total: int
    stage_count: int
    items: tuple[WorkItem, ...]
    stage_ranges: tuple[dict[str, Any], ...]


def _source_titles(markdown: str) -> dict[int, str]:
    titles: dict[int, str] = {}
    for line in markdown.splitlines():
        match = _ITEM_LINE.match(line)
        if not match:
            continue
        number, title = int(match.group(1)), match.group(2).strip()
        if number in titles:
            raise ValueError(f"duplicate source item number {number}")
        titles[number] = title
    return titles


def load_catalog(registry_text: str, source_markdown: str) -> Catalog:
    """Parse registry and prove all 1,585 IDs/titles match the source markdown."""
    try:
        registry = json.loads(registry_text)
    except json.JSONDecodeError as exc:
        raise ValueError(f"registry JSON is invalid: {exc}") from exc

    required = {"schema_version", "source_total", "stage_count", "stage_ranges", "work_packages", "item_registry"}
    missing = required - registry.keys()
    if missing:
        raise ValueError(f"registry missing keys: {sorted(missing)}")

    source_total = int(registry["source_total"])
    stage_count = int(registry["stage_count"])
    rows = registry["item_registry"]
    if len(rows) != source_total:
        raise ValueError(f"registry declares {source_total} items but contains {len(rows)}")

    source = _source_titles(source_markdown)
    if len(source) != source_total:
        raise ValueError(f"source markdown contains {len(source)} numbered items, expected {source_total}")

    stage_ranges = sorted(registry["stage_ranges"], key=lambda row: int(row["first"]))
    if len(stage_ranges) != stage_count:
        raise ValueError(f"registry declares {stage_count} stages but contains {len(stage_ranges)}")
    expected = 1
    for stage in stage_ranges:
        first, last = int(stage["first"]), int(stage["last"])
        if first != expected or last < first:
            raise ValueError(f"stage ranges are not contiguous at stage {stage.get('stage')}")
        if int(stage["count"]) != last - first + 1:
            raise ValueError(f"incorrect item count in stage {stage.get('stage')}")
        expected = last + 1
    if expected != 1561:
        raise ValueError(f"regular stages must cover 1..1560, ended at {expected - 1}")

    ownership: dict[int, str] = {}
    packages = registry["work_packages"]
    package_ids = [str(package.get("id", "")) for package in packages]
    expected_packages = {f"WP{i:02d}" for i in range(1, 17)}
    if len(package_ids) != len(set(package_ids)) or set(package_ids) != expected_packages:
        raise ValueError("registry work_packages must define WP01-WP16 exactly once")
    for package in packages:
        owner = str(package["id"])
        for span in package.get("ranges", []):
            first, last = int(span["first"]), int(span["last"])
            if first < 1 or last < first or last > 1560:
                raise ValueError(f"{owner} has out-of-range source span {first}..{last}")
            for number in range(first, last + 1):
                if number in ownership:
                    raise ValueError(f"item {number} assigned to multiple work packages")
                ownership[number] = owner
    expected_sequential = set(range(1, 1561))
    actual_sequential = set(ownership)
    if actual_sequential != expected_sequential:
        missing_owners = sorted(expected_sequential - actual_sequential)
        extra_owners = sorted(actual_sequential - expected_sequential)
        raise ValueError(
            f"work-package ownership must cover 1..1560 exactly; "
            f"missing={missing_owners[:20]}, extra={extra_owners[:20]}"
        )
    for number in range(1561, 1586):
        if number in ownership:
            raise ValueError(f"cross-cutting item {number} unexpectedly assigned to stage package")
        ownership[number] = "WP17"

    stage_for_item: dict[int, int] = {}
    for stage in stage_ranges:
        for number in range(int(stage["first"]), int(stage["last"]) + 1):
            stage_for_item[number] = int(stage["stage"])

    items: list[WorkItem] = []
    seen: set[int] = set()
    for row in rows:
        if not isinstance(row, list) or len(row) != 5:
            raise ValueError(f"invalid item registry row: {row!r}")
        number, title, stage_value, stage_title, source_status = row
        number = int(number)
        if number in seen:
            raise ValueError(f"duplicate registry item number {number}")
        seen.add(number)
        if number not in source:
            raise ValueError(f"registry item {number} is absent from source markdown")
        if source[number] != title:
            raise ValueError(
                f"source title mismatch for item {number}: registry={title!r}, source={source[number]!r}"
            )
        owner = ownership.get(number)
        if owner is None:
            raise ValueError(f"item {number} has no work-package owner")
        stage_number = None if stage_value == "X" else int(stage_value)
        expected_stage = stage_for_item.get(number)
        if number <= 1560 and stage_number != expected_stage:
            raise ValueError(
                f"registry stage mismatch for item {number}: "
                f"item_registry={stage_number}, stage_ranges={expected_stage}"
            )
        if number >= 1561 and stage_number is not None:
            raise ValueError(f"cross-cutting item {number} must use stage marker X")
        items.append(WorkItem(
            id=f"GEN-PROD-{number:04d}",
            source_number=number,
            title=title,
            owner=owner,
            dependencies=(),
            status=Status.NOT_STARTED,
            schedule_enabled=False,
            stage_number=stage_number,
            stage_title=stage_title,
            work_package=owner,
        ))

    if seen != set(range(1, source_total + 1)):
        missing_numbers = sorted(set(range(1, source_total + 1)) - seen)
        raise ValueError(f"registry has missing source IDs: {missing_numbers[:20]}")
    if set(source) != seen:
        raise ValueError("source markdown and registry contain different source ID sets")

    return Catalog(
        schema_version=str(registry["schema_version"]),
        source_total=source_total,
        stage_count=stage_count,
        items=tuple(items),
        stage_ranges=tuple(stage_ranges),
    )


def build_production_queue(registry_text: str, source_markdown: str) -> ProductionQueue:
    """Build the production queue without inventing execution dependencies."""
    catalog = load_catalog(registry_text, source_markdown)
    return ProductionQueue(catalog.items)
