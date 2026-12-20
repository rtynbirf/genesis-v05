import json
import unittest

from GENESIS.production.engine.registry_loader import build_production_queue, load_catalog
from GENESIS.production.engine.production_queue import Status


def fixture():
    rows = []
    lines = []
    for number in range(1, 1586):
        title = f"Source item {number}"
        stage = 1 if number <= 1560 else "X"
        stage_title = "Main stage" if number <= 1560 else "Cross-cutting production systems"
        rows.append([number, title, stage, stage_title, "NOT_STARTED"])
        lines.append(f"{number}. {title}")
    registry = {
        "schema_version": "test",
        "source_total": 1585,
        "stage_count": 1,
        "stage_ranges": [{
            "stage": 1, "title": "Main stage", "first": 1, "last": 1560, "count": 1560
        }],
        "work_packages": [
            {"id": f"WP{index:02d}", "ranges": (
                [{
                    "stage": 1, "title": "Main stage",
                    "first": 1, "last": 1560, "count": 1560
                }] if index == 1 else []
            )}
            for index in range(1, 17)
        ],
        "item_registry": rows,
    }
    return json.dumps(registry), "\n".join(lines)


class RegistryLoaderTests(unittest.TestCase):
    def test_imports_all_source_items_without_fabricating_dependencies(self):
        registry, source = fixture()
        catalog = load_catalog(registry, source)
        self.assertEqual(len(catalog.items), 1585)
        self.assertEqual(catalog.items[0].id, "GEN-PROD-0001")
        self.assertEqual(catalog.items[-1].id, "GEN-PROD-1585")
        self.assertEqual(catalog.items[-1].work_package, "WP17")
        queue = build_production_queue(registry, source)
        self.assertEqual(queue.snapshot()["total"], 1585)
        self.assertEqual(queue.snapshot()["counts"], {Status.NOT_STARTED.value: 1585})
        self.assertFalse(any(item.schedule_enabled for item in queue.items.values()))

    def test_missing_work_package_ownership_is_rejected(self):
        registry, source = fixture()
        data = json.loads(registry)
        data["work_packages"][0]["ranges"] = []
        with self.assertRaisesRegex(ValueError, "ownership must cover 1..1560 exactly"):
            load_catalog(json.dumps(data), source)

    def test_stage_registry_mismatch_is_rejected(self):
        registry, source = fixture()
        data = json.loads(registry)
        data["item_registry"][0][2] = 2
        with self.assertRaisesRegex(ValueError, "registry stage mismatch"):
            load_catalog(json.dumps(data), source)

    def test_missing_work_package_definition_is_rejected(self):
        registry, source = fixture()
        data = json.loads(registry)
        data["work_packages"].pop()
        with self.assertRaisesRegex(ValueError, "must define WP01-WP16 exactly once"):
            load_catalog(json.dumps(data), source)

    def test_source_title_mismatch_is_rejected(self):
        registry, source = fixture()
        with self.assertRaisesRegex(ValueError, "title mismatch"):
            load_catalog(registry, source.replace("1. Source item 1", "1. Wrong title", 1))

    def test_missing_source_item_is_rejected(self):
        registry, source = fixture()
        with self.assertRaisesRegex(ValueError, "contains 1584 numbered items"):
            load_catalog(registry, "\n".join(source.splitlines()[1:]))

    def test_duplicate_registry_id_is_rejected(self):
        registry, source = fixture()
        data = json.loads(registry)
        data["item_registry"][1][0] = 1
        with self.assertRaisesRegex(ValueError, "duplicate registry item"):
            load_catalog(json.dumps(data), source)


if __name__ == "__main__":
    unittest.main()
