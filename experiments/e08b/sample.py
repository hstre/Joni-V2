"""Locate the fixed E08b public JOURNAL sample, without replay or execution."""
import argparse
import hashlib
import json
from pathlib import PurePosixPath
import subprocess

PIN = "7b3ebdc8682006116e51f4246b63c749faf7880c"


def sample(repo):
    def git(*args):
        return subprocess.check_output(["git", "-C", repo, *args])
    paths = sorted(git("ls-tree", "-r", "--name-only", PIN, "state/layer9.journal").decode().splitlines())
    rows = []
    for path in paths:
        if not path.endswith(".jsonl"):
            continue
        for line, raw in enumerate(git("show", f"{PIN}:{path}").splitlines(), 1):
            o = json.loads(raw)
            p = o.get("payload", {})
            if o.get("operator") != "method_propose" or o.get("actor") != "joni":
                continue
            if not {"name", "summary", "steps"} <= p.keys():
                continue
            key = f"{PurePosixPath(path).name}:{line}"
            rows.append((hashlib.sha256(key.encode()).hexdigest(), key, p))
    rows.sort(key=lambda t: (t[0], t[1]))
    if len(rows) < 12:
        raise ValueError("fewer than twelve eligible records")
    return len(rows), rows[:12]


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("v1", help="Git checkout or repository containing the pinned V1 commit")
    args = ap.parse_args()
    total, rows = sample(args.v1)
    print(f"eligible={total}")
    for _, key, p in rows:
        print(json.dumps({"key": key, "name": p["name"],
                          "has_summary": bool(p["summary"].strip()),
                          "step_count": len(p["steps"])}, ensure_ascii=False))
