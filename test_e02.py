import json
from pathlib import Path
import shutil
import tempfile
import unittest

from evidence_e02 import declared_lineage
from measure_e02 import HERE, qualifies, run


class E02Test(unittest.TestCase):
    def test_predefined_acceptance(self):
        calls, stats = run()
        self.assertTrue(qualifies(stats))
        self.assertEqual(stats["always_open"]["open_supported"], 3)
        self.assertEqual(calls["lineage"]["c02"].groups, (("r1", "r2"),))
        self.assertEqual(calls["lineage"]["c03"].groups, (("r1",), ("r2",)))
        self.assertEqual(calls["lineage"]["c05"].verdict, "review")
        self.assertEqual(calls["lineage"]["c10"].verdict, "candidate")
        self.assertEqual(calls["lineage"]["c12"].unresolved, ("r2", "r3"))

    def test_unidentifiable_and_order_independent(self):
        cases = json.loads((HERE / "cases.json").read_text())
        self.assertEqual(cases["c07"], cases["c08"])
        calls, _ = run()
        for arm in calls.values():
            self.assertEqual(arm["c07"], arm["c08"])
        for rows in cases.values():
            target = [r for r in rows if r["version"] == "v1"]
            self.assertEqual(declared_lineage(target), declared_lineage(target[::-1]))

    def test_freeze_detects_reference_or_input_changes(self):
        for name in ("cases.json", "reference.json"):
            with self.subTest(name=name), tempfile.TemporaryDirectory() as tmp:
                folder = Path(tmp) / "e02"
                shutil.copytree(HERE, folder)
                file = folder / name
                file.write_bytes(file.read_bytes() + b"\n")
                with self.assertRaisesRegex(ValueError, "freeze mismatch"):
                    run(folder)
