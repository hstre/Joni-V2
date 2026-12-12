"""Run readers without case IDs or reference; only then open the scoring key."""
from collections import Counter
import hashlib
import itertools
import json
from pathlib import Path
from evidence_e02 import always_open, count_reports, declared_lineage, e01

HERE = Path(__file__).parent / "experiments" / "e02"
ARMS = {"count": count_reports, "E01": e01, "lineage": declared_lineage,
        "always_open": always_open}
SUPPORTED = {"c03", "c10", "c11"}
METRICS = ("false_confirmations", "false_merges", "open", "open_supported",
           "missed_counterexamples", "unresolved_reports")


def score(calls, truth):
    totals = dict.fromkeys(METRICS, 0)
    for cid, actual in calls.items():
        expected = truth[cid]
        groups = expected["groups"]
        if expected["expected"] not in {"open", "candidate", "review"}:
            raise ValueError("invalid reference verdict")
        members = [r for g in groups for r in g]
        if len(set(members)) != len(members):
            raise ValueError("ambiguous reference membership")
        known = {rid: i for i, group in enumerate(groups) for rid in group}
        totals["false_confirmations"] += (
            actual.verdict == "candidate" and expected["expected"] != "candidate"
        )
        totals["open"] += actual.verdict == "open"
        totals["open_supported"] += cid in SUPPORTED and actual.verdict != "candidate"
        totals["missed_counterexamples"] += (
            expected["expected"] == "review" and actual.verdict != "review"
        )
        totals["unresolved_reports"] += len(actual.unresolved)
        for group in actual.groups:
            totals["false_merges"] += sum(
                known.get(a) != known.get(b)
                for a, b in itertools.combinations(group, 2)
                if cid in SUPPORTED and a in known and b in known
            )
    return totals


def run(folder=HERE):
    declared = {name: digest for digest, name in
                (line.split() for line in (folder / "SHA256SUMS").read_text().splitlines())}
    if set(declared) != {"PROTOKOLL.md", "cases.json", "reference.json"}:
        raise ValueError("incomplete freeze manifest")
    contents = {name: (folder / name).read_bytes() for name in declared if name != "reference.json"}
    for name in contents:
        if hashlib.sha256(contents[name]).hexdigest() != declared[name]:
            raise ValueError(f"freeze mismatch: {name}")
    inputs = json.loads(contents["cases.json"])
    # Version scope is identical for all arms, so it cannot explain their differences.
    calls = {name: {cid: reader(tuple(dict(r) for r in rows if r["version"] == "v1"))
                    for cid, rows in inputs.items()}
             for name, reader in ARMS.items()}
    key = (folder / "reference.json").read_bytes()
    if hashlib.sha256(key).hexdigest() != declared["reference.json"]:
        raise ValueError("freeze mismatch: reference.json")
    truth = json.loads(key)
    if inputs.keys() != truth.keys() or not SUPPORTED <= truth.keys():
        raise ValueError("reference does not match the trial")
    for cid, rows in inputs.items():
        actual = Counter(r["id"] for r in rows if r["version"] == "v1")
        expected = Counter(rid for group in truth[cid]["groups"] for rid in group)
        if actual != expected:
            raise ValueError("reference report membership does not match the trial")
    return calls, {name: score(results, truth) for name, results in calls.items()}


def qualifies(metrics):
    candidate = metrics["lineage"]
    return (all(candidate["false_confirmations"] < metrics[arm]["false_confirmations"]
                for arm in ("count", "E01"))
            and not any(candidate[k] for k in (
                "false_merges", "open_supported", "missed_counterexamples"))
            and metrics["always_open"]["open_supported"] > 0)


if __name__ == "__main__":
    calls, metrics = run()
    print("case " + " ".join(ARMS))
    for cid in calls["lineage"]:
        print(cid, *(calls[a][cid].verdict for a in ARMS))
    print(json.dumps(metrics, indent=2))
    print("local criterion:", "met" if qualifies(metrics) else "not met")
    raise SystemExit(0 if qualifies(metrics) else 1)
