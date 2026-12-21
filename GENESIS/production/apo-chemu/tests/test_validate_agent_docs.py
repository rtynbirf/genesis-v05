# -*- coding: utf-8 -*-
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import validate_agent_docs as v  # noqa: E402

TZ = "| AS-LC-1 | Требование | Проверка |\n| AS-LC-2 | Ещё | Тест |\n"
RM = "Работа закрывает AS-LC-1 и ссылается на D1.\n"
BR = "### F1. Находка\nИсточник: x.\n**Решение D1.** сделать.\n" + "".join(
    f"### F{i}. Н\nИсточник: x.\n**Решение D{i}.** ок.\n" for i in range(2, 10))


class Docs(unittest.TestCase):
    def test_real_docs_pass(self):
        errs = v.check(v.TZ.read_text(encoding="utf-8"), v.ROADMAP.read_text(encoding="utf-8"),
                       v.BRIEF.read_text(encoding="utf-8"))
        self.assertEqual(errs, [])

    def test_ok_minimal(self):
        self.assertEqual(v.check(TZ, RM, BR, root=HERE.parent), [])

    def test_missing_check_column(self):
        e = v.check("| AS-LC-1 | Требование |  |\n", RM, BR, root=HERE.parent)
        self.assertTrue(any("C1" in x for x in e))

    def test_duplicate_id(self):
        e = v.check(TZ + "| AS-LC-1 | Повтор | Тест |\n", RM, BR, root=HERE.parent)
        self.assertTrue(any("повтор" in x for x in e))

    def test_roadmap_dangling_requirement(self):
        e = v.check(TZ, RM + "AS-LC-9\n", BR, root=HERE.parent)
        self.assertTrue(any("C3" in x for x in e))

    def test_unknown_decision(self):
        e = v.check(TZ, RM + "D12\n", BR, root=HERE.parent)
        self.assertTrue(any("C4" in x for x in e))

    def test_missing_file(self):
        e = v.check(TZ + "| AS-LC-3 | См. `NO_SUCH_FILE_X.md` | Тест |\n", RM, BR, root=HERE.parent)
        self.assertTrue(any("C5" in x for x in e))

    def test_finding_without_decision(self):
        e = v.check(TZ, RM, BR.replace("**Решение D5.** ок.\n", ""), root=HERE.parent)
        self.assertTrue(any("C6" in x for x in e))


if __name__ == "__main__":
    unittest.main()
