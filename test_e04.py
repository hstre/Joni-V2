from pathlib import Path
import subprocess
import sys
import unittest
from measure_e04 import check, demo
from transfer_e04 import Transfer


class E04Test(unittest.TestCase):
    def test_trace_and_fresh_process(self):
        self.assertTrue(check(demo()))
        script = Path(__file__).with_name("measure_e04.py")
        first = subprocess.check_output([sys.executable, str(script)], timeout=10)
        again = subprocess.check_output([sys.executable, str(script)], timeout=10)
        self.assertEqual(first, again)

    def test_untried_and_duplicate_local_source(self):
        t = Transfer()
        t.offer("v3", "peer")
        t.adopt("v3")
        with self.assertRaises(ValueError):
            t.return_feedback("v3")
        t.run_local("v3", "a", "zero-b")
        t.run_local("v3", "b", "zero-b")
        self.assertEqual(len(t.evidence("v3")), 1)
        self.assertEqual(t.evaluate("v3"), "waiting")
        with self.assertRaises(ValueError):
            t.imported("v3", "spoof", "local:zero-b", "pass", "4")

    def test_conflicting_copy_is_not_admitted(self):
        t = Transfer()
        t.offer("v3", "peer")
        t.adopt("v3")
        t.imported("v3", "a", "remote-b", "pass", "4")
        with self.assertRaises(ValueError):
            t.imported("v3", "b", "remote-b", "fail", "5")
        self.assertEqual(len(t.reports), 1)
