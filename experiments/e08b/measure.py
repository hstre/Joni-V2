"""Summarize the frozen E08b hand-coded judgments; no semantic auto-grader."""
import argparse
from collections import Counter
import json
from pathlib import Path
from sample import sample

def summarize(repo, judgments):
    total, rows = sample(repo)
    if [r[1] for r in rows] != [j[0] for j in judgments]:
        raise ValueError("judgment coordinates differ from the frozen sample")
    allowed = {"missing", "ambiguous", "present"}
    evaluable = []
    weak = 0
    for (_, _, record), (_, i, o, b, _) in zip(rows, judgments, strict=True):
        if (i, o, b) == ("excluded",) * 3:
            continue
        if not set((i, o, b)) <= allowed:
            raise ValueError("unknown or partly excluded rating")
        evaluable.append((i, o, b))
        weak += bool(record["name"].strip() and record["summary"].strip())
    return {
        "eligible_records": total, "sampled": len(rows),
        "excluded": len(rows) - len(evaluable), "evaluable": len(evaluable),
        "weak_nonempty": weak, "all_three_present": evaluable.count(("present",) * 3),
        "fields": {k: dict(Counter(r[i] for r in evaluable)) for i, k in enumerate("IOB")},
    }

if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("v1")
    args = ap.parse_args()
    judgments = json.loads(Path(__file__).with_name("judgments.json").read_text())
    print(json.dumps(summarize(args.v1, judgments), sort_keys=True))
