"""E01: declared method lineage, evidence reuse and counterexamples."""
import sqlite3
from typing import NamedTuple


class State(NamedTuple):
    reports: int
    trials: int
    sources: int
    missing: int
    verdict: str


class Ledger:
    def __init__(self, path):
        self.db = sqlite3.connect(path)
        self.db.executescript("""
            PRAGMA foreign_keys = ON;
            CREATE TABLE IF NOT EXISTS method(
                id TEXT PRIMARY KEY NOT NULL, parent TEXT REFERENCES method(id),
                CHECK(id <> parent));
            CREATE TABLE IF NOT EXISTS trial(
                id TEXT PRIMARY KEY NOT NULL, source TEXT,
                outcome TEXT NOT NULL CHECK(outcome IN ('pass', 'fail')));
            CREATE TABLE IF NOT EXISTS report(
                id TEXT PRIMARY KEY NOT NULL, method TEXT NOT NULL REFERENCES method(id),
                trial TEXT NOT NULL REFERENCES trial(id));
        """)

    def close(self):
        self.db.close()

    def method(self, name, parent=None):
        # Parents must already exist. No reparenting through this API.
        with self.db:
            self.db.execute("INSERT INTO method VALUES (?,?)", (name, parent))

    def observe(self, report, method, trial, source, outcome):
        with self.db:
            self.db.execute("INSERT INTO trial VALUES (?,?,?)",
                            (trial, (source or '').strip() or None, outcome))
            self.db.execute("INSERT INTO report VALUES (?,?,?)", (report, method, trial))

    def forward(self, report, method, previous):
        with self.db:
            cursor = self.db.execute("""
                INSERT INTO report SELECT ?, ?, trial FROM report WHERE id=?
            """, (report, method, previous))
            if not cursor.rowcount:
                raise KeyError(previous)

    def state(self, name):
        # Only unchanged copies inherit reports here. A changed procedure starts
        # a separate family until its applicability has been reviewed.
        row = self.db.execute("""
            WITH RECURSIVE ancestors(id, parent) AS (
                SELECT id, parent FROM method WHERE id=?
                UNION
                SELECT m.id, m.parent FROM method m JOIN ancestors a ON m.id=a.parent
            ), family(id) AS (
                SELECT id FROM ancestors WHERE parent IS NULL
                UNION
                SELECT m.id FROM method m JOIN family f ON m.parent=f.id
            )
            SELECT count(r.id), count(DISTINCT t.id), count(DISTINCT t.source),
                   count(DISTINCT CASE WHEN t.source IS NULL THEN t.id END),
                   max(t.outcome='fail'), count(f.id)
            FROM family f LEFT JOIN report r ON r.method=f.id
            LEFT JOIN trial t ON r.trial=t.id
        """, (name,)).fetchone()
        reports, trials, sources, missing, failure, found = row
        if not found:
            raise KeyError(name)
        verdict = 'review' if failure else (
            'candidate' if sources >= 2 and not missing else 'open')
        return State(reports, trials, sources, missing, verdict)


def experiment():
    ledger = Ledger(':memory:')
    try:
        ledger.method('A')
        ledger.method('B', 'A')
        ledger.method('C', 'B')
        ledger.observe('r1', 'A', 't1', 'd1', 'pass')
        ledger.forward('r2', 'B', 'r1')
        ledger.forward('r3', 'C', 'r2')
        ledger.forward('r4', 'A', 'r3')
        print('Rückkehr', ledger.state('A'))
        ledger.observe('r5', 'C', 't2', 'd2', 'pass')
        print('Weitere Quelle', ledger.state('A'))
        values = [0, 2, 4]
        filtered = [x for x in values if x != 0]
        result = sum(filtered) / len(filtered)
        expected = sum(values) / len(values)
        ledger.observe('r6', 'B', 't3', 'd3', 'pass' if result == expected else 'fail')
        print('Null ist gültig', result, 'statt', expected, ledger.state('C'))
    finally:
        ledger.close()


if __name__ == '__main__':
    experiment()
