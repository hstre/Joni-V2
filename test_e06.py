from contextlib import closing
import json
from pathlib import Path
import sqlite3
import tempfile
import unittest

from runner_e05 import run
from runner_e06 import AFTER, BEFORE, initialize_e06, metadata, produce, consume, view


class HandoffTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.source = self.root / "artifact"
        self.work = self.root / "work.sqlite"
        self.identity = ("123", "1", "test-revision")

    def test_exact_continuation_twice(self):
        self.assertEqual(produce(self.source, *self.identity), BEFORE)
        original = (self.source / "state.sqlite").read_bytes()
        expected = {"before": BEFORE, "after": AFTER, "retry_unchanged": True}
        for work in (self.work, self.root / "retry.sqlite"):
            self.assertEqual(consume(self.source, work, *self.identity), expected)
        self.assertEqual((self.source / "state.sqlite").read_bytes(), original)

    def test_missing_does_not_create_new_db(self):
        with self.assertRaises(FileNotFoundError):
            consume(self.source, self.work, *self.identity)
        self.assertFalse(self.work.exists())

    def test_wrong_identity_or_changed_payload(self):
        produce(self.source, *self.identity)
        path = self.source / "manifest.json"
        m = json.loads(path.read_text())
        for key in ("producer", "run_id", "attempt", "revision", "sequence", "schema"):
            with self.subTest(key=key):
                path.write_text(json.dumps({**m, key: "wrong"}))
                with self.assertRaisesRegex(ValueError, "metadata or digest"):
                    consume(self.source, self.work, *self.identity)
        path.write_text(json.dumps(m))
        db_file = self.source / "state.sqlite"
        db_file.write_bytes(db_file.read_bytes() + b"x")
        with self.assertRaisesRegex(ValueError, "metadata or digest"):
            consume(self.source, self.work, *self.identity)
        self.assertFalse(self.work.exists())

    def test_valid_but_stale_snapshot_does_not_continue(self):
        produce(self.source, *self.identity)
        database = self.source / "state.sqlite"
        with closing(sqlite3.connect(database)) as db, db:
            db.execute("DELETE FROM observations")
        (self.source / "manifest.json").write_text(json.dumps(metadata(database, *self.identity)))
        with self.assertRaisesRegex(ValueError, "predecessor state"):
            consume(self.source, self.work, *self.identity)
        self.assertFalse(self.work.exists())

    def test_invalid_oldest_row_does_not_block_valid_trial(self):
        with closing(sqlite3.connect(":memory:")) as db:
            initialize_e06(db)
            with db:
                db.executemany("INSERT INTO queue(job,version,dataset) VALUES (?,?,?)",
                               [("bad", "v2", "zero-b"), ("good", "v3", "zero-b")])
            run(db, 2, quarantine=True)
            snapshot = view(db)
            self.assertEqual(snapshot["quarantined"], [["bad", "fixture does not match method version"]])
            self.assertEqual(snapshot["observations"], [["v3", "zero-b", "4", "pass"]])
            self.assertEqual(snapshot["decisions"], {"v2": "waiting", "v3": "fixture_pass"})
            run(db, 2, quarantine=True)
            self.assertEqual(snapshot, view(db))
