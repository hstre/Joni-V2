from contextlib import closing
from pathlib import Path
import shutil
import tempfile
import unittest

from continuity import JsonExaminer, Ledger, examine
from measure_e03 import DATA, fixture, passed, run


class E03Test(unittest.TestCase):
    def test_frozen_experiment(self):
        checks, controls = run()
        self.assertTrue(passed(checks, controls), (checks, controls))

    def test_stale_draft_does_not_replace_a_confirmed_correction(self):
        with closing(Ledger(":memory:")) as ledger:
            ledger.source("s", "A source")
            ledger.method("m", "A method")
            ledger.propose("a", "claim", "Initial", "s", "m")
            ledger.confirm("a")
            ledger.propose("b", "claim", "Correction", "s", "m", "a")
            ledger.propose("c", "claim", "Draft with old parent", "s", "m", "a")
            ledger.confirm("b")
            with self.assertRaisesRegex(ValueError, "stale predecessor"):
                ledger.confirm("c")
            self.assertEqual([p.id for p in ledger.premises()], ["b"])
            self.assertNotIn(b"old parent", examine(ledger, JsonExaminer()))
            self.assertEqual(ledger.history(), [("a", None, 1), ("b", "a", 1), ("c", "a", 0)])

    def test_fixture_cannot_change_without_detection(self):
        with tempfile.TemporaryDirectory() as tmp:
            where = Path(tmp) / "data"
            shutil.copytree(DATA, where)
            f = where / "fixture.json"
            f.write_bytes(f.read_bytes() + b"\n")
            with self.assertRaisesRegex(ValueError, "freeze mismatch"):
                fixture(where)
