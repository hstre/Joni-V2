"""Replay the frozen local trace, then verify the exact stage-level outcomes."""
import hashlib
from pathlib import Path
from transfer_e04 import Transfer

DATA = Path(__file__).parent / "experiments" / "e04"


def demo():
    digest, filename = (DATA / "SHA256SUMS").read_text().split()
    if filename != "PROTOKOLL.md" or hashlib.sha256((DATA / filename).read_bytes()).hexdigest() != digest:
        raise ValueError("freeze mismatch")
    t, stages = Transfer(), []
    def stage(version):
        stages.append((t.operative, len(t.evidence(version)), t.evaluate(version)))
    t.offer("v2", "peer-a")
    stage("v2")
    t.adopt("v2")
    failed = t.run_local("v2", "test-a", "zero-a")
    stage("v2")
    failed_feedback = t.return_feedback("v2")
    t.offer("v3", "peer-b")
    t.adopt("v3")
    t.imported("v3", "foreign", "remote-b", "pass", "4")
    t.forward("v3", "relabelled", "foreign")
    stage("v3")
    naive_false_positive = sum(v == "v3" for v, _ in t.reports) >= 2
    newest_would_replace = next(reversed(t.offers)) != t.operative
    new = t.run_local("v3", "test-b", "zero-b")
    stage("v3")
    passed_feedback = t.return_feedback("v3")
    return (stages, (naive_false_positive, newest_would_replace), failed, new, failed_feedback, passed_feedback, t.audit)


def check(trace):
    stages, naive, failed, new, fail_msg, pass_msg, audit = trace
    return (stages == [("v1", 0, "waiting"), ("v1", 1, "rejected"),
                       ("v1", 1, "waiting"), ("v1", 2, "recommend")]
            and naive == (True, True) and (failed.value, failed.outcome) == ("3", "fail")
            and (new.value, new.outcome) == ("4", "pass")
            and fail_msg == ("peer-a", "v2", "rejected", (failed,))
            and pass_msg == ("peer-b", "v3", "recommend", (new,))
            and [row[0] for row in audit] ==
            ["offer", "adopt_as_proposal", "local_trial", "feedback", "offer",
             "adopt_as_proposal", "import", "forward", "local_trial", "feedback"])


if __name__ == "__main__":
    trace = demo()
    print("stages:", trace[0])
    print("bad counting and latest-offer controls:", trace[1])
    print("failed:", trace[2], "new:", trace[3])
    print("local criterion:", "met" if check(trace) else "not met")
    raise SystemExit(0 if check(trace) else 1)
