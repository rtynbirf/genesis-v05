"""Cross-stage import and callable-contract smoke tests for the GENESIS production graph."""
import importlib
import inspect
import unittest

from GENESIS.production.production_orchestrator import STAGE_MODULES


class AllStageContractsTests(unittest.TestCase):
    def test_every_registered_stage_imports(self):
        for number, module_name in STAGE_MODULES.items():
            with self.subTest(stage=number):
                module = importlib.import_module(f"GENESIS.production.stages.{module_name}")
                builder = getattr(module, "build_package", None)
                if builder is None:
                    builders = [
                        getattr(module, name)
                        for name in dir(module)
                        if name.startswith("build_") and callable(getattr(module, name))
                    ]
                    self.assertEqual(
                        len(builders), 1,
                        f"Stage {number} must expose build_package or exactly one build_* builder",
                    )
                    builder = builders[0]
                parameters = inspect.signature(builder).parameters
                self.assertTrue(parameters, f"Stage {number} builder must accept a payload")
                first = next(iter(parameters.values()))
                self.assertIn(
                    first.kind,
                    (inspect.Parameter.POSITIONAL_ONLY,
                     inspect.Parameter.POSITIONAL_OR_KEYWORD),
                    f"Stage {number} payload must be positional",
                )

    def test_cross_cutting_module_imports(self):
        module = importlib.import_module(
            "GENESIS.production.stages.cross_cutting_production_systems"
        )
        self.assertTrue(callable(getattr(module, "build_package", None)))


if __name__ == "__main__":
    unittest.main()
