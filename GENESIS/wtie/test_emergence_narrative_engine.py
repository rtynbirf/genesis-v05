import json
import unittest
from pathlib import Path
from emergence_narrative_engine import validate_transformation, stage_lens

class ENETests(unittest.TestCase):
    def node(self):
        return {"verbs":["ВОЗНИКАТЬ","ВЗАИМОДЕЙСТВОВАТЬ","ИЗМЕНЯТЬСЯ"],
          "initial_conditions":"Two characters share a space",
          "trigger_or_difference":"One moves an object",
          "interaction":"The other reacts and redirects it",
          "state_transition":"The object changes hands",
          "observable_consequence":"Their relation changes",
          "evidence":[{"status":"OBSERVED","reference":"animatic://shot-010"}],
          "alternatives":["direct handoff","object rolls"],"comparison_basis":"readability"}
    def test_valid_causal_node(self):
        self.assertEqual(validate_transformation(self.node())["status"],"VALID")
    def test_static_catalog_rejected(self):
        n=self.node(); n["static_description_only"]=True
        self.assertEqual(validate_transformation(n)["status"],"NEEDS_REWORK")
    def test_missing_interaction_rejected(self):
        n=self.node(); n["interaction"]=""
        self.assertEqual(validate_transformation(n)["status"],"NEEDS_REWORK")
    def test_observation_needs_reference(self):
        n=self.node(); n["evidence"]=[{"status":"OBSERVED"}]
        self.assertEqual(validate_transformation(n)["status"],"NEEDS_REWORK")
    def test_parallel_alternatives_preserved(self):
        n=self.node(); n.pop("comparison_basis")
        r=validate_transformation(n)
        self.assertEqual(r["status"],"VALID"); self.assertTrue(r["warnings"])
    def test_unknown_verb_rejected(self):
        n=self.node(); n["verbs"].append("ОПИСЫВАТЬ")
        self.assertEqual(validate_transformation(n)["status"],"NEEDS_REWORK")
    def test_all_1585_positions_resolve(self):
        p=(Path(__file__).resolve().parents[2]/"AAPS/source/emergence_narrative_registry_overlay.v0.1.0.json")
        overlay=json.loads(p.read_text(encoding="utf-8"))
        self.assertEqual(len(overlay["stage_crosswalk"]),71)
        for i in range(1,1586):
            self.assertTrue(stage_lens(overlay,i)["dominant_verbs"])
    def test_out_of_range_rejected(self):
        with self.assertRaises(ValueError): stage_lens({},0)

if __name__=="__main__": unittest.main()
