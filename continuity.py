"""E03: source-bound revisions and two local examiner adapters."""
from contextlib import closing
import csv
from dataclasses import asdict, dataclass
import io
import json
import sqlite3
from typing import Protocol


@dataclass(frozen=True)
class Premise:
    id: str
    family: str
    text: str
    source: str
    source_text: str
    method: str
    method_text: str


class Examiner(Protocol):
    def examine(self, premises: tuple[Premise, ...]) -> bytes:
        """Send an examiner request and return the capture in this local test."""
        ...


class Ledger:
    def __init__(self, path):
        self.db = sqlite3.connect(path)
        self.db.executescript("""
            PRAGMA foreign_keys=ON;
            CREATE TABLE IF NOT EXISTS source(
                id TEXT NOT NULL PRIMARY KEY, text TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS method_version(
                id TEXT NOT NULL PRIMARY KEY, text TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS revision(
                seq INTEGER PRIMARY KEY,
                id TEXT NOT NULL UNIQUE,
                family TEXT NOT NULL, text TEXT NOT NULL,
                source_id TEXT NOT NULL REFERENCES source(id),
                method_id TEXT NOT NULL REFERENCES method_version(id),
                replaces TEXT REFERENCES revision(id));
            CREATE TABLE IF NOT EXISTS confirmation(
                seq INTEGER PRIMARY KEY,
                revision_id TEXT NOT NULL UNIQUE REFERENCES revision(id));
        """)

    def close(self):
        self.db.close()

    def source(self, id, text):
        with self.db:
            self.db.execute("INSERT INTO source VALUES (?, ?)", (id, text))

    def method(self, id, text):
        with self.db:
            self.db.execute("INSERT INTO method_version VALUES (?, ?)", (id, text))

    def propose(self, id, family, text, source, method, replaces=None):
        with self.db:
            if replaces is not None and not self.db.execute(
                "SELECT 1 FROM revision WHERE id=? AND family=?", (replaces, family)
            ).fetchone():
                raise ValueError("predecessor missing or outside this premise family")
            self.db.execute("""
                INSERT INTO revision (id, family, text, source_id, method_id, replaces)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (id, family, text, source, method, replaces))

    def confirm(self, id):
        # Trusted local caller only. This experiment is not an authorization layer.
        # Atomic compare-and-advance: a draft cannot replace a different head.
        with self.db:
            cursor = self.db.execute("""
                INSERT INTO confirmation (revision_id)
                SELECT proposed.id FROM revision proposed
                WHERE proposed.id=? AND proposed.replaces IS (
                    SELECT prior.id FROM confirmation c
                    JOIN revision prior ON c.revision_id=prior.id
                    WHERE prior.family=proposed.family
                    ORDER BY c.seq DESC LIMIT 1
                )
            """, (id,))
            if not cursor.rowcount:
                raise ValueError("unknown revision or stale predecessor")

    def premises(self, scope="confirmed"):
        queries = {
            "confirmed": """WHERE r.id = (
                SELECT prior.id FROM confirmation c
                JOIN revision prior ON c.revision_id=prior.id
                WHERE prior.family=r.family ORDER BY c.seq DESC LIMIT 1)""",
            "latest": """WHERE r.seq = (SELECT MAX(n.seq) FROM revision n WHERE n.family=r.family)""",
            "all": "",
        }
        query = """
            SELECT r.id, r.family, r.text, s.id, s.text, m.id, m.text
            FROM revision r JOIN source s ON r.source_id=s.id
            JOIN method_version m ON r.method_id=m.id
        """ + queries[scope] + " ORDER BY r.family, r.seq"
        return tuple(Premise(*row) for row in self.db.execute(query))

    def history(self):
        return list(self.db.execute("""
            SELECT r.id, r.replaces, c.seq IS NOT NULL FROM revision r
            LEFT JOIN confirmation c ON c.revision_id=r.id ORDER BY r.seq
        """))


def record(payload: bytes) -> bytes:
    """The local examiner captures the complete request with no hidden context."""
    return payload


class JsonExaminer:
    def examine(self, premises):
        return record(json.dumps({"premises": [asdict(p) for p in premises]},
                                 ensure_ascii=False).encode("utf-8"))


class TsvExaminer:
    def examine(self, premises):
        buf = io.StringIO(newline="")
        writer = csv.DictWriter(buf, tuple(Premise.__dataclass_fields__), dialect="excel-tab")
        writer.writeheader()
        writer.writerows(asdict(p) for p in premises)
        return record(buf.getvalue().encode("utf-8"))


ADAPTERS = {"A": JsonExaminer, "B": TsvExaminer}


def examine(ledger: Ledger, examiner: Examiner) -> bytes:
    return examiner.examine(ledger.premises())


if __name__ == "__main__":
    import argparse
    import sys

    parser = argparse.ArgumentParser(description="Capture a local examiner request")
    parser.add_argument("database")
    parser.add_argument("adapter", choices=ADAPTERS)
    args = parser.parse_args()
    with closing(Ledger(args.database)) as ledger:
        sys.stdout.buffer.write(examine(ledger, ADAPTERS[args.adapter]()))
