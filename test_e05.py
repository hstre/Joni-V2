import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest

RUNNER = Path(__file__).with_name("runner_e05.py")


class E05Test(unittest.TestCase):
    def test_restart_and_actual_decision(self):
        with tempfile.TemporaryDirectory() as root:
            db = str(Path(root) / "research.sqlite")
            def cmd(*args, expected=0):
                p = subprocess.run([sys.executable,str(RUNNER),db,*args],
                                   capture_output=True,text=True,timeout=10)
                self.assertEqual(p.returncode,expected,p.stderr)
                return json.loads(p.stdout) if p.stdout else None
            before = cmd("seed")
            self.assertEqual(before, {"operative":"v1","observations":[],
                "decisions":{"v2":"waiting","v3":"waiting","v4":"blocked_no_matching_trial"}})
            cmd("cycle","--interrupt-before-commit",expected=73)
            self.assertEqual(cmd("status"),before)
            after = cmd("cycle")
            self.assertEqual(after, {"operative":"v1",
                "observations":[["v2","zero-a","3","fail"],["v3","zero-b","4","pass"]],
                "decisions":{"v2":"rejected","v3":"recommend","v4":"blocked_no_matching_trial"}})
            self.assertEqual(cmd("retry-alias"),after)
            self.assertEqual(cmd("cycle"),after)
            self.assertEqual(cmd("status"),after)
            with sqlite3.connect(db) as conn:
                conn.execute("INSERT INTO queue(job,version,dataset) VALUES ('mismatch','v2','zero-b')")
            cmd("cycle",expected=1)
            self.assertEqual(cmd("status"),after)
