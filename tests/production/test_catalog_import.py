import unittest

from GENESIS.production.engine.catalog_import import (
    build_production_queue, load_catalog_records, parse_work_package_ranges,
)
from GENESIS.production.engine.production_queue import Status


ROADMAP = """
### WP01 — Strategy
- Диапазоны: 1–2; 3–4
### WP02 — Visual
- Диапазоны: 5–6
### WP03 — Sound
- Диапазоны: 7–8
### WP04 — Assets
- Диапазоны: 9–10
### WP05 — Animation
- Диапазоны: 11–12
### WP06 — Render
- Диапазоны: 13–14
### WP07 — Edit
- Диапазоны: 15–16
### WP08 — QA
- Диапазоны: 17–18
### WP09 — Publish
- Диапазоны: 19–20
### WP10 — 2D
- Диапазоны: 21–22
### WP11 — Stop motion
- Диапазоны: 23–24
### WP12 — Hybrid
- Диапазоны: 25–26
### WP13 — VFX
- Диапазоны: 27–28
### WP14 — Tech
- Диапазоны: 29–30
### WP15 — Management
- Диапазоны: 31–32
### WP16 — Legal
- Диапазоны: 33–34
### WP17 — Cross-cutting
"""

SOURCE = "\n".join(
    [f"### Этап {i}. Stage {i} (пункты {(i-1)*2+1}–{i*2})"
     + f"\n{(i-1)*2+1}. Item {(i-1)*2+1}\n{i*2}. Item {i*2}"
     for i in range(1, 18)]
) + "\n"


class CatalogImportTests(unittest.TestCase):
    def test_roadmap_work_packages_cover_expected_owners(self):
        packages = parse_work_package_ranges(ROADMAP)
        self.assertEqual(len(packages), 17)
        self.assertEqual(packages["WP17"], [(1561, 1585)])

    def test_catalog_preserves_ids_titles_stage_and_owner(self):
        rows = load_catalog_records(SOURCE, ROADMAP, expected_total=34)
        self.assertEqual(len(rows), 34)
        self.assertEqual(rows[0].source_number, 1)
        self.assertEqual(rows[0].title, "Item 1")
        self.assertEqual(rows[0].stage_number, 1)
        self.assertEqual(rows[0].owner, "WP01")
        self.assertEqual(rows[-1].owner, "WP16")

    def test_missing_source_id_fails_closed(self):
        broken = SOURCE.replace("17. Item 17\n", "")
        with self.assertRaisesRegex(ValueError, "catalog ID mismatch"):
            load_catalog_records(broken, ROADMAP, expected_total=34)

    def test_duplicate_source_id_fails_closed(self):
        broken = SOURCE + "1. Duplicate\n"
        with self.assertRaisesRegex(ValueError, "duplicate source ID"):
            load_catalog_records(broken, ROADMAP, expected_total=34)

    def test_imported_items_are_not_runnable_before_dag_setup(self):
        queue = build_production_queue(SOURCE, ROADMAP, expected_total=34)
        self.assertEqual(len(queue.items), 34)
        self.assertTrue(all(item.status == Status.NOT_STARTED
                            for item in queue.items.values()))
        self.assertTrue(all(not item.schedule_enabled
                            for item in queue.items.values()))
        self.assertIsNone(queue.claim_next("WP01"))

