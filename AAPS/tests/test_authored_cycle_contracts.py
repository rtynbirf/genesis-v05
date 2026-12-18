import copy, json, unittest
from AAPS.tools.validate_authored_cycle_contracts import validate, REG

class ContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(REG.read_text(encoding="utf-8"))

    def test_canonical_eight_cycle_baseline_valid(self):
        self.assertEqual(validate(self.data), [])

    def test_exact_eight_ids(self):
        data = copy.deepcopy(self.data)
        data["cycles"].pop()
        self.assertTrue(any("exactly once" in x for x in validate(data)))

    def test_production_stays_disabled(self):
        data = copy.deepcopy(self.data)
        data["cycles"][0]["production_enabled"] = True
        self.assertTrue(any("production must remain disabled" in x for x in validate(data)))

    def test_canonical_status_cannot_be_downgraded(self):
        data = copy.deepcopy(self.data)
        data["canonical"] = False
        self.assertTrue(any("canonical must remain true" in x for x in validate(data)))

    def test_ratification_flag_cannot_reopen_design_authority(self):
        data = copy.deepcopy(self.data)
        data["owner_ratification_required"] = True
        self.assertTrue(any("owner ratification must be false" in x for x in validate(data)))

    def test_dependency_cycle_rejected(self):
        data = copy.deepcopy(self.data)
        next(c for c in data["cycles"] if c["id"] == "C12")["dependencies"] = ["F28"]
        self.assertTrue(any("cycle" in x for x in validate(data)))

    def test_consumers_match_dependencies(self):
        data = copy.deepcopy(self.data)
        data["consumers"]["C12"] = []
        self.assertTrue(any("consumers mismatch" in x for x in validate(data)))

if __name__ == "__main__":
    unittest.main()
