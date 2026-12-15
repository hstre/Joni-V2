"""E06: bounded, same-run GitHub Actions handoff of a synthetic ledger."""
import argparse
from contextlib import closing
from hashlib import sha256
import json
from pathlib import Path
import sqlite3

from runner_e05 import initialize, run, state

QUEUE = [("a", "v2", "zero-a"), ("b", "v3", "zero-b"), ("c", "v4", None)]
BEFORE = {"operative": "v1", "decisions": {
    "v2": "rejected", "v3": "waiting", "v4": "blocked_no_matching_trial"},
    "observations": [["v2", "zero-a", "3", "fail"]], "quarantined": []}
AFTER = {"operative": "v1", "decisions": {
    "v2": "rejected", "v3": "fixture_pass", "v4": "blocked_no_matching_trial"},
    "observations": BEFORE["observations"] + [["v3", "zero-b", "4", "pass"]],
    "quarantined": []}


def initialize_e06(db):
    initialize(db)
    db.execute("CREATE TABLE quarantined(seq INTEGER PRIMARY KEY, reason TEXT NOT NULL)")


def view(db):
    result = state(db)
    # A single successful fixture is not E04's independent corroboration.
    decisions = result["decisions"]
    result["decisions"] = {k: "fixture_pass" if v == "recommend" else v
                           for k, v in decisions.items()}
    result["quarantined"] = [list(row) for row in db.execute(
        "SELECT q.job, x.reason FROM quarantined x JOIN queue q USING(seq) ORDER BY q.seq")]
    return result


def metadata(database, run_id, attempt, revision):
    return {"schema": 1, "sequence": 1, "producer": "produce",
            "run_id": run_id, "attempt": attempt, "revision": revision,
            "sha256": sha256(database.read_bytes()).hexdigest()}


def produce(output, run_id, attempt, revision):
    output.mkdir()
    database = output / "state.sqlite"
    with closing(sqlite3.connect(database)) as conn:
        initialize_e06(conn)
        with conn:
            conn.executemany("INSERT INTO queue(job,version,dataset) VALUES (?,?,?)", QUEUE)
        run(conn, 1, quarantine=True)
        if view(conn) != BEFORE:
            raise ValueError("unexpected producer state")
    (output / "manifest.json").write_text(
        json.dumps(metadata(database, run_id, attempt, revision)) + "\n")
    return BEFORE


def consume(source, work, run_id, attempt, revision):
    database = source / "state.sqlite"
    manifest = json.loads((source / "manifest.json").read_text())
    if manifest != metadata(database, run_id, attempt, revision):
        raise ValueError("snapshot metadata or digest mismatch")
    with closing(sqlite3.connect(database.resolve().as_uri() + "?mode=ro", uri=True)) as inp:
        before = view(inp)
        queue = inp.execute("SELECT job,version,dataset FROM queue ORDER BY seq").fetchall()
        if before != BEFORE or queue != QUEUE:
            raise ValueError("unexpected predecessor state")
        # Never change the provided snapshot, and never resume an existing output.
        work.touch(exist_ok=False)
        with closing(sqlite3.connect(work)) as conn:
            inp.backup(conn)
            run(conn, 1, quarantine=True)
            after = view(conn)
            run(conn, 1, quarantine=True)
            if after != AFTER or view(conn) != after:
                raise ValueError("unexpected continuation or duplicate observation")
    return {"before": before, "after": after, "retry_unchanged": True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["produce", "consume"])
    parser.add_argument("artifact", type=Path)
    parser.add_argument("work", type=Path, nargs="?")
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--attempt", required=True)
    parser.add_argument("--revision", required=True)
    args = parser.parse_args()
    identity = (args.run_id, args.attempt, args.revision)
    if args.command == "produce" and args.work is None:
        result = produce(args.artifact, *identity)
    elif args.command == "consume" and args.work is not None:
        result = consume(args.artifact, args.work, *identity)
    else:
        parser.error("consume requires a new work database; produce does not take one")
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
