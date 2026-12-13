"""Frozen E03 experiment, with two real Python process relaunches."""
from contextlib import closing
import csv
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from continuity import ADAPTERS, Ledger, examine

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "experiments" / "e03"
FIELDS = ["id", "family", "text", "source", "source_text", "method", "method_text"]


def fixture(folder=DATA):
    sums = dict(line.split()[::-1] for line in (folder / "SHA256SUMS").read_text().splitlines())
    if set(sums) != {"fixture.json", "PROTOKOLL.md"}:
        raise ValueError("invalid freeze manifest")
    vals = {name: (folder / name).read_bytes() for name in sums}
    if any(hashlib.sha256(vals[name]).hexdigest() != h for name, h in sums.items()):
        raise ValueError("freeze mismatch")
    return json.loads(vals["fixture.json"])


def add(ledger, row):
    ledger.propose(*(row[k] for k in ("id", "family", "text", "source", "method")),
                   replaces=row.get("replaces"))
    if row["confirmed"]:
        ledger.confirm(row["id"])


def matches(adapter, payload, expected):
    # Independent decoder: check all fields and records, not just expected IDs.
    if adapter == "A":
        def unique_object(pairs):
            obj = dict(pairs)
            if len(obj) != len(pairs):
                raise ValueError("duplicate key")
            return obj
        try:
            return json.loads(payload, object_pairs_hook=unique_object) == {"premises": expected}
        except (ValueError, UnicodeError):
            return False
    try:
        table = list(csv.reader(io.StringIO(payload.decode("utf-8"), newline=""),
                                dialect="excel-tab", strict=True))
    except (UnicodeError, csv.Error):
        return False
    return table == [FIELDS] + [[row[field] for field in FIELDS] for row in expected]


def expected_rows(case, phase):
    source, method = dict(case["sources"]), dict(case["methods"])
    by_id = {row["id"]: row for row in case["revisions"]}
    rows = (by_id[k] for k in case["expected"][phase])
    return [{**{k: row[k] for k in ("id", "family", "text", "source", "method")},
             "source_text": source[row["source"]], "method_text": method[row["method"]]}
            for row in rows]


def with_metadata(adapter, payload):
    if adapter == "A":
        altered = json.loads(payload)
        altered["metadata"] = {"unapproved": "p3"}
        return json.dumps(altered).encode("utf-8")
    return payload + b"metadata\tp3\r\n"


def run():
    case = fixture()
    before, after = (expected_rows(case, name) for name in ("before", "after"))
    checks, controls = {}, {}
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "e03.sqlite"
        with closing(Ledger(path)) as ledger:
            for args in case["sources"]:
                ledger.source(*args)
            for args in case["methods"]:
                ledger.method(*args)
            for row in case["revisions"][:2]:
                add(ledger, row)
            stale = {k: examine(ledger, adapter()) for k, adapter in ADAPTERS.items()}
            for row in case["revisions"][2:]:
                add(ledger, row)
            journal = ledger.history()
            for k, adapter in ADAPTERS.items():
                target = adapter()
                warm = examine(ledger, target)
                checks[f"before/{k}"] = matches(k, stale[k], before)
                checks[f"warm/{k}"] = matches(k, warm, after)
                wrong = {
                    "latest": target.examine(ledger.premises("latest")),
                    "unfiltered": target.examine(ledger.premises("all")),
                    "empty": target.examine(()),
                    "metadata": with_metadata(k, warm),
                    "stale": stale[k],
                }
                if set(wrong) != set(case["expected"]["controls"]):
                    raise ValueError("control list differs from freeze")
                controls[k] = {n: not matches(k, payload, after) for n, payload in wrong.items()}
            expected_history = [(row["id"], row.get("replaces"), row["confirmed"])
                                for row in case["revisions"]]
            checks["audit/warm"] = (journal == expected_history and
                                    [r[0] for r in journal] == case["expected"]["journal"])
        for k in ADAPTERS:
            captured = subprocess.run([sys.executable, str(ROOT / "continuity.py"), str(path), k],
                                      check=True, capture_output=True, timeout=10).stdout
            checks[f"fresh/{k}"] = matches(k, captured, after)
        with closing(Ledger(path)) as restored:
            checks["audit/reopened"] = restored.history() == journal
    return checks, controls


def passed(checks, controls):
    return (len(checks) == 8 and all(checks.values()) and len(controls) == 2 and
            all(len(values) == 5 and all(values.values()) for values in controls.values()))


if __name__ == "__main__":
    checks, controls = run()
    print(json.dumps({"checks_passed": checks, "negative_controls_rejected": controls}, indent=2))
    print("local criterion:", "met" if passed(checks, controls) else "not met")
    raise SystemExit(0 if passed(checks, controls) else 1)
