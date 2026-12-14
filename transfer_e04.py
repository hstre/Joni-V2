"""Model-free transfer trial. No execution of received code or external messages."""
from dataclasses import dataclass
from fractions import Fraction


@dataclass(frozen=True)
class Observation:
    origin: str
    outcome: str
    local: bool
    value: str


# Only synthetic laboratory procedures and datasets, defined by the runner.
METHODS = {"v2": lambda xs: [x for x in xs if x != 0], "v3": list}
DATASETS = {"zero-a": ("v2", (0, 2, 4), 2), "zero-b": ("v3", (0, 4, 8), 4)}


class Transfer:
    """A proposal and its evidence mailbox; deliberately no activation operation."""
    operative = "v1"

    def __init__(self):
        self.audit = []
        self.feedback = []
        self.offers = {}
        self.adopted = set()
        self.reports = {}
        self.decisions = {}

    def offer(self, version, sender):
        if version not in METHODS or version in self.offers:
            raise ValueError("unknown or repeated offer")
        self.offers[version] = sender
        self.audit.append(("offer", version, sender))

    def adopt(self, version):
        if version not in self.offers or version in self.adopted:
            raise ValueError("offer required exactly once")
        self.adopted.add(version)
        self.audit.append(("adopt_as_proposal", version))

    def _record(self, version, report_id, observation, route):
        if version not in self.adopted:
            raise ValueError("proposal not adopted")
        key = (version, report_id)
        if key in self.reports:
            raise ValueError("duplicate report ID")
        known = [r for (v, _), r in self.reports.items()
                 if v == version and r.origin == observation.origin]
        if known and known[0] != observation:
            raise ValueError("conflicting observation for the same origin")
        self.reports[key] = observation
        self.audit.append((route, version, report_id, observation))

    def imported(self, version, report_id, origin, outcome, value):
        if not origin.startswith("remote-") or outcome not in {"pass", "fail"}:
            raise ValueError("invalid synthetic import")
        self._record(version, report_id, Observation(origin, outcome, False, value), "import")

    def forward(self, version, report_id, previous_id):
        self._record(version, report_id, self.reports[version, previous_id], "forward")

    def run_local(self, version, report_id, dataset):
        applicable, values, expected = DATASETS[dataset]
        if version != applicable:
            raise ValueError("wrong fixture for method version")
        xs = METHODS[version](values)
        value = Fraction(sum(xs), len(xs))
        r = Observation("local:" + dataset, "pass" if value == expected else "fail",
                        True, str(value))
        self._record(version, report_id, r, "local_trial")
        return r

    def evidence(self, version):
        return {r.origin: r for (v, _), r in self.reports.items() if v == version}

    def evaluate(self, version):
        evidence = tuple(self.evidence(version).values())
        if version not in self.adopted or not any(r.local for r in evidence):
            return "waiting"
        if any(r.outcome == "fail" for r in evidence):
            return "rejected"
        return "recommend" if len(evidence) >= 2 else "waiting"

    def return_feedback(self, version):
        decision = self.evaluate(version)
        if decision == "waiting" or version in self.decisions:
            raise ValueError("completed local review required exactly once")
        self.decisions[version] = decision
        message = (self.offers[version], version, decision,
                   tuple(r for r in self.evidence(version).values() if r.local))
        self.feedback.append(message)
        self.audit.append(("feedback", *message))
        return message
