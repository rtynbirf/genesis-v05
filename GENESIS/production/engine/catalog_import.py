"""Import the canonical 1,585-item source catalog into the GENESIS queue.

The importer preserves source IDs and titles, derives stage metadata from the
source document and WP ownership from the master roadmap. Imported work stays
unscheduled until INT installs a reviewed dependency DAG.
"""
from __future__ import annotations

from dataclasses import dataclass
import re
from typing import Iterable

from GENESIS.production.engine.production_queue import ProductionQueue, WorkItem


_STAGE = re.compile(r"^### Этап (\d+)\. (.+?) \(пункты (\d+)–(\d+)\)\s*$")
_ITEM = re.compile(r"^(\d+)\.\s+(.+?)\s*$")
_WP_HEADING = re.compile(r"^### WP(\d{2})\b")
_RANGES = re.compile(r"^- Диапазоны:\s*(.+)$")


@dataclass(frozen=True)
class CatalogRecord:
    source_number: int
    title: str
    stage_number: int | None
    stage_title: str | None
    owner: str


def _parse_ranges(value: str) -> list[tuple[int, int]]:
    ranges = []
    for token in value.split(";"):
        match = re.fullmatch(r"\s*(\d+)\s*[–-]\s*(\d+)\s*", token)
        if not match:
            raise ValueError(f"invalid work-package range: {token!r}")
        first, last = map(int, match.groups())
        if first < 1 or last < first:
            raise ValueError(f"invalid work-package range: {token!r}")
        ranges.append((first, last))
    return ranges


def parse_work_package_ranges(roadmap_text: str) -> dict[str, list[tuple[int, int]]]:
    """Read WP01-WP17 ownership directly from the canonical roadmap."""
    packages: dict[str, list[tuple[int, int]]] = {}
    current: str | None = None
    for line in roadmap_text.splitlines():
        heading = _WP_HEADING.match(line)
        if heading:
            current = f"WP{heading.group(1)}"
            if current in packages:
                raise ValueError(f"duplicate work-package section: {current}")
            packages[current] = []
            continue
        if current:
            match = _RANGES.match(line)
            if match:
                packages[current].extend(_parse_ranges(match.group(1)))
            # The next heading ends the current section.
            if line.startswith("### ") and not heading:
                current = None
    packages.setdefault("WP17", []).append((1561, 1585))
    if set(packages) != {f"WP{i:02d}" for i in range(1, 18)}:
        raise ValueError("roadmap must define WP01-WP17")
    for owner, ranges in packages.items():
        if not ranges:
            raise ValueError(f"{owner} has no source ranges")
    return packages


def load_catalog_records(source_text: str, roadmap_text: str,
                         expected_total: int = 1585) -> list[CatalogRecord]:
    packages = parse_work_package_ranges(roadmap_text)
    stage_ranges: list[tuple[int, int, int, str]] = []
    records: dict[int, CatalogRecord] = {}
    current_stage: tuple[int, str] | None = None

    for raw_line in source_text.splitlines():
        line = raw_line.strip()
        stage = _STAGE.match(line)
        if stage:
            number, title, first, last = stage.groups()
            current_stage = (int(number), title)
            stage_ranges.append((int(first), int(last), int(number), title))
            continue
        if line.startswith("#"):
            # Cross-cutting systems are outside the 71 sequential production stages.
            current_stage = None
        item = _ITEM.match(line)
        if not item:
            continue
        number, title = item.groups()
        source_number = int(number)
        if source_number in records:
            raise ValueError(f"duplicate source ID: {source_number}")
        owner = next((wp for wp, ranges in packages.items()
                      if any(first <= source_number <= last for first, last in ranges)), None)
        if owner is None:
            raise ValueError(f"source ID {source_number} has no WP owner")
        stage_number = current_stage[0] if current_stage else None
        stage_title = current_stage[1] if current_stage else None
        records[source_number] = CatalogRecord(
            source_number, title, stage_number, stage_title, owner
        )

    expected_ids = set(range(1, expected_total + 1))
    actual_ids = set(records)
    missing = sorted(expected_ids - actual_ids)
    extra = sorted(actual_ids - expected_ids)
    if missing or extra:
        raise ValueError(f"catalog ID mismatch; missing={missing[:10]}, extra={extra[:10]}")
    for first, last, stage_number, title in stage_ranges:
        for source_number in range(first, last + 1):
            record = records.get(source_number)
            if record is None or record.stage_number != stage_number:
                raise ValueError(
                    f"stage {stage_number} range mismatch at source ID {source_number}"
                )
    return [records[number] for number in sorted(records)]


def build_production_queue(source_text: str, roadmap_text: str,
                           checkpoint_path: str | None = None,
                           expected_total: int = 1585) -> ProductionQueue:
    """Create the canonical queue; do not make unplanned items runnable."""
    records = load_catalog_records(source_text, roadmap_text, expected_total)
    items = [
        WorkItem(
            id=f"GEN-PROD-{record.source_number:04d}",
            source_number=record.source_number,
            title=record.title,
            owner=record.owner,
            stage_number=record.stage_number,
            stage_title=record.stage_title,
            work_package=record.owner,
            schedule_enabled=False,
        )
        for record in records
    ]
    return ProductionQueue(items, checkpoint_path=checkpoint_path)
