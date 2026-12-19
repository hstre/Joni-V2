"""E08a: offline fixture planning only; no runtime or queue mutation."""
from collections import Counter
from fractions import Fraction
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from transfer_e04 import DATASETS, METHODS

CONTRACT = dict(problem="mean", input="nonnegative_integer_counts",
                output="fraction", domain="nonempty_zero_allowed", zero="count")
# The reference labels are not consulted by any policy.
CASES = (
    ("A", "v3", {}, "fit"),
    ("B", "v4", {}, "fit"),
    ("C", "v4", {"output": "float"}, "mismatch"),
    ("D", "v4", {"zero": None}, "unknown"),
    ("E", "v4", {"domain": "positive_only"}, "mismatch"),
    ("F", "v4", {"problem": "median"}, "mismatch"),
    ("G", "v3", {"zero": "discard"}, "mismatch"),
    ("H", "v4", {"input": "measurements"}, "mismatch"),
    ("I", "v3", {"output": None}, "unknown"),
    ("J", "v4", {"output": None, "domain": "positive_only"}, "mismatch"),
)

def contract_fit(declared):
    pairs = [(declared.get(key), expected) for key, expected in CONTRACT.items()]
    if any(v is not None and v != expected for v, expected in pairs):
        return "mismatch"
    return "unknown" if any(v is None for v, _ in pairs) else "fit"

def measure():
    counts = {key: Counter() for key in ("version", "tag", "contract")}
    for label, version, changes, truth in CASES:
        declared = CONTRACT | changes
        results = {
            "version": "fit" if version == "v3" else "mismatch",
            "tag": "fit" if declared["problem"] == "mean" else "mismatch",
            "contract": contract_fit(declared),
        }
        print(label, truth, *results.values())
        for policy, observed in results.items():
            counts[policy][truth, observed] += 1
        assert results["contract"] == truth, label
    for policy, tally in counts.items():
        print(policy, "valid_fit", tally["fit", "fit"],
              "missed_fit", sum(tally["fit", x] for x in ("mismatch", "unknown")),
              "invalid_fit", tally["mismatch", "fit"],
              "unknown_fit", tally["unknown", "fit"])
    assert contract_fit(CONTRACT.copy()) == "fit"
    _, values, expected = DATASETS["zero-a"]
    for version, should_pass in (("v2", False), ("v3", True)):
        xs = METHODS[version](values)  # Only the existing local synthetic functions.
        got = Fraction(sum(xs), len(xs))
        print("behavior_control", version, got, "expected", expected)
        assert (got == expected) == should_pass

if __name__ == "__main__":
    measure()
