"""One bounded local research cycle over immutable fixture procedures."""
import argparse
from contextlib import closing
from fractions import Fraction
import json
import os
import sqlite3

from transfer_e04 import DATASETS, METHODS


def run(db, steps, crash=False, *, quarantine=False):
    for _ in range(steps):
        with db:
            db.execute("BEGIN IMMEDIATE")
            item = db.execute("""
                SELECT q.seq,q.version,q.dataset FROM queue q LEFT JOIN observations o
                USING (version,dataset) WHERE q.dataset IS NOT NULL AND o.version IS NULL
                """ + ("AND q.seq NOT IN (SELECT seq FROM quarantined) " if quarantine else "") + """
                ORDER BY q.seq LIMIT 1
            """).fetchone()
            if item is None:
                break
            seq, version, dataset = item
            fixture = DATASETS.get(dataset)
            if fixture is None or fixture[0] != version or version not in METHODS:
                if not quarantine:
                    raise ValueError("fixture does not match method version")
                db.execute("INSERT INTO quarantined VALUES (?,?)",
                           (seq, "fixture does not match method version"))
                continue
            _, values, expected = fixture
            xs = METHODS[version](values)
            value = Fraction(sum(xs), len(xs))
            db.execute("INSERT INTO observations VALUES (?,?,?,?)",
                       (version, dataset, str(value), "pass" if value == expected else "fail"))
            if crash:
                os._exit(73)  # deliberate rollback control in this local experiment
    return state(db)


def state(db):
    rows = db.execute("SELECT version,dataset,value,outcome FROM observations ORDER BY version,dataset")
    observations = [list(r) for r in rows]
    decisions = db.execute("""
        SELECT q.version,CASE
          WHEN SUM(CASE WHEN o.outcome='fail' THEN 1 ELSE 0 END)>0 THEN 'rejected'
          WHEN SUM(CASE WHEN o.outcome='pass' THEN 1 ELSE 0 END)>0 THEN 'recommend'
          WHEN COUNT(q.dataset)=0 THEN 'blocked_no_matching_trial'
          ELSE 'waiting' END
        FROM queue q LEFT JOIN observations o USING(version,dataset) GROUP BY q.version
    """)
    return {"operative":"v1","decisions":dict(decisions),"observations":observations}


def initialize(db):
    db.executescript("""
      CREATE TABLE IF NOT EXISTS queue(seq INTEGER PRIMARY KEY,
        job TEXT NOT NULL UNIQUE, version TEXT NOT NULL, dataset TEXT);
      CREATE TABLE IF NOT EXISTS observations(version TEXT NOT NULL, dataset TEXT NOT NULL,
        value TEXT NOT NULL, outcome TEXT NOT NULL CHECK(outcome IN ('pass','fail')),
        PRIMARY KEY(version,dataset));
    """)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database")
    parser.add_argument("command", choices=["seed","status","cycle","retry-alias"])
    parser.add_argument("--steps", type=int, choices=range(1,11), default=2)
    parser.add_argument("--interrupt-before-commit", action="store_true")
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database)) as db:
        db.execute("PRAGMA foreign_keys=ON")
        initialize(db)
        if args.command == "seed":
            with db:
                db.executemany("INSERT OR IGNORE INTO queue(job,version,dataset) VALUES (?,?,?)",
                    [("a","v2","zero-a"),("b","v3","zero-b"),("c","v4",None)])
        elif args.command == "retry-alias":
            with db:
                db.execute("INSERT OR IGNORE INTO queue(job,version,dataset) VALUES (?,?,?)",
                           ("renamed-a","v2","zero-a"))
        result = (run(db,args.steps,args.interrupt_before_commit)
                  if args.command == "cycle" else state(db))
        print(json.dumps(result,sort_keys=True))


if __name__ == "__main__":
    main()
