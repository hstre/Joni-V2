"""Local experiment: recover exact bytes and publish one durable successor."""
from contextlib import closing
from dataclasses import dataclass
from hashlib import sha256
import os
import sqlite3


def digest(payload):
    return sha256(payload).hexdigest()


@dataclass(frozen=True)
class Predecessor:
    run: int
    artifact: int
    sequence: int
    sha256: str


def recover(pointer, primary, backup):
    """Stores are separately configured lookups keyed by trusted artifact identity."""
    for store in (primary, backup):
        payload = store.get((pointer.run, pointer.artifact))
        if payload is not None and digest(payload) == pointer.sha256:
            return payload
    raise LookupError(f"unavailable exact predecessor: {pointer!r}")


def initialize(path, payload):
    """Deliberate genesis for the experiment; publish never initializes."""
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("""CREATE TABLE log (
            generation INTEGER PRIMARY KEY, parent TEXT,
            digest TEXT NOT NULL, payload BLOB NOT NULL)""")
        db.execute("INSERT INTO log VALUES (0,NULL,?,?)", (digest(payload), payload))


def _connect(path):
    return sqlite3.connect(path.resolve().as_uri() + "?mode=rw", uri=True, timeout=5)


def publish(path, expected, payload, *, interrupt=None):
    """Apply one compare-and-swap to the authoritative log and candidate bytes."""
    generation, parent = expected
    candidate = digest(payload)
    with closing(_connect(path)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        row = db.execute("""SELECT generation,parent,digest,payload
                            FROM log ORDER BY generation DESC LIMIT 1""").fetchone()
        if row is None or digest(row[3]) != row[2]:
            raise ValueError("invalid authoritative head")
        current_generation, current_parent, current_digest, _ = row
        if (current_generation, current_parent, current_digest) == (
            generation + 1, parent, candidate
        ):
            return "already_published"
        if (current_generation, current_digest) != expected:
            return "stale_predecessor"
        db.execute("INSERT INTO log VALUES (?,?,?,?)", (generation + 1, parent, candidate, payload))
        if interrupt == "before":
            os._exit(73)
    if interrupt == "after":
        os._exit(74)
    return "published"
