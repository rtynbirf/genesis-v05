import copy, json, unittest
from AAPS.tools.validate_authored_cycle_contracts import validate, REG
class ContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.data=json.loads(REG.read_text(encoding="utf-8"))
    def test_registry_valid(self): self.assertEqual(validate(self.data),[])
    def test_exact_eight_ids(self):
        d=copy.deepcopy(self.data); d["cycles"].pop(); self.assertTrue(validate(d))
    def test_no_production_activation(self):
        d=copy.deepcopy(self.data); d["cycles"][0]["production_enabled"]=True; self.assertTrue(any("production must remain disabled" in x for x in validate(d)))
    def test_no_canonical_promotion(self):
        d=copy.deepcopy(self.data); d["canonical"]=True; self.assertTrue(any("canonical must remain false" in x for x in validate(d)))
    def test_cycle_rejected(self):
        d=copy.deepcopy(self.data); next(c for c in d["cycles"] if c["id"]=="C12")["dependencies"]=["F28"]; self.assertTrue(any("cycle" in x for x in validate(d)))
    def test_consumers_match(self):
        d=copy.deepcopy(self.data); d["consumers"]["C12"]=[]; self.assertTrue(any("consumers mismatch" in x for x in validate(d)))
if __name__=="__main__": unittest.main()
