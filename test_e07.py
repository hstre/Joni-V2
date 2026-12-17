from contextlib import closing
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest

from publication_e07 import Predecessor, digest, initialize, publish, recover


WORKER = """
from pathlib import Path
import sys, time
from publication_e07 import digest, publish
p, candidate, phase, barrier = sys.argv[1:]
if barrier:
    Path(barrier + candidate).touch()
    deadline = time.monotonic() + 5
    while not Path(barrier).exists():
        if time.monotonic() > deadline:
            raise TimeoutError("barrier")
        time.sleep(0.01)
print(publish(Path(p), (0, digest(b'prior')), candidate.encode(), interrupt=phase))
"""


class PublicationTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.path = self.root / "authoritative.sqlite"
        self.expected = (0, digest(b"prior"))
        initialize(self.path, b"prior")

    def snapshot(self):
        with closing(sqlite3.connect(self.path)) as db:
            return db.execute("SELECT generation,payload FROM log ORDER BY generation").fetchall()

    def worker(self, candidate, phase="", barrier=""):
        return subprocess.Popen([sys.executable, "-c", WORKER, str(self.path),
                                 candidate, phase, str(barrier)], text=True,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE)

    def finish(self, p):
        try:
            stdout, stderr = p.communicate(timeout=10)
        finally:
            if p.poll() is None:
                p.kill()
                p.communicate()
        self.assertEqual(stderr, "")
        return p.returncode, stdout.strip()

    def test_exact_or_stop_on_expiry(self):
        p = Predecessor(55, 12, 4, digest(b"state"))
        self.assertEqual(recover(p, {(55, 12): b"state"}, {}), b"state")
        catalog = {(56, 13): b"newer", (54, 11): b"state"}
        with self.assertRaisesRegex(LookupError, "sequence=4"):
            recover(p, catalog, {})
        with self.assertRaises(LookupError):
            recover(p, catalog, {(55, 12): b"wrong bytes"})
        self.assertEqual(recover(p, catalog, {(55, 12): b"state"}), b"state")

    def test_two_independent_consumers_one_durable_successor(self):
        import time

        barrier = self.root / "start"
        a, b = [self.worker(x, barrier=barrier) for x in ("a", "b")]
        try:
            until = time.monotonic() + 5
            while not all((self.root / ("start" + x)).exists() for x in ("a", "b")):
                if time.monotonic() > until:
                    self.fail("children did not reach barrier")
                time.sleep(0.01)
            barrier.touch()
            outcomes = {"a": self.finish(a), "b": self.finish(b)}
        finally:
            for proc in (a, b):
                if proc.poll() is None:
                    proc.kill()
                    proc.communicate()
        self.assertCountEqual(outcomes.values(), [(0, "published"), (0, "stale_predecessor")])
        winner = next(x for x, result in outcomes.items() if result[1] == "published")
        self.assertEqual(self.snapshot(), [(0, b"prior"), (1, winner.encode())])

    def test_crash_before_commit_needs_retry(self):
        self.assertEqual(self.finish(self.worker("a", "before")), (73, ""))
        self.assertEqual(self.snapshot(), [(0, b"prior")])
        self.assertEqual(self.finish(self.worker("a")), (0, "published"))
        self.assertEqual(self.snapshot(), [(0, b"prior"), (1, b"a")])

    def test_crash_after_commit_does_not_duplicate_publication(self):
        self.assertEqual(self.finish(self.worker("a", "after")), (74, ""))
        self.assertEqual(self.snapshot(), [(0, b"prior"), (1, b"a")])
        self.assertEqual(self.finish(self.worker("a")), (0, "already_published"))
        self.assertEqual(self.finish(self.worker("b")), (0, "stale_predecessor"))
        self.assertEqual(self.snapshot(), [(0, b"prior"), (1, b"a")])

    def test_absence_does_not_reseed(self):
        absent = self.root / "absent.sqlite"
        with self.assertRaises(sqlite3.OperationalError):
            publish(absent, self.expected, b"first")
        self.assertFalse(absent.exists())

    def test_blind_last_writer_control_loses_first_successor(self):
        # Both selected generation 0, but blind writes do not test it at commit.
        with closing(sqlite3.connect(self.path)) as db, db:
            db.execute("CREATE TABLE blind (slot INTEGER PRIMARY KEY, payload BLOB NOT NULL)")
            db.execute("INSERT INTO blind VALUES (0,?)", (b"prior",))
            for successor in (b"a", b"b"):
                db.execute("UPDATE blind SET payload=? WHERE slot=0", (successor,))
            self.assertEqual(db.execute("SELECT payload FROM blind").fetchone(), (b"b",))
