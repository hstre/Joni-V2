"""Experimental, read-only provenance comparison; accepts synthetic declarations."""
from dataclasses import dataclass
from joni import Ledger


@dataclass(frozen=True)
class Decision:
    verdict: str
    groups: tuple[tuple[str, ...], ...] = ()
    unresolved: tuple[str, ...] = ()


def _groups(mapping):
    buckets = {}
    for report, key in mapping.items():
        buckets.setdefault(key, []).append(report)
    return tuple(sorted(tuple(sorted(ids)) for ids in buckets.values()))


def count_reports(rows):
    return Decision("candidate" if len(rows) >= 2 else "open",
                    tuple((r["id"],) for r in rows))


def always_open(rows):
    return Decision("open", unresolved=tuple(sorted(r["id"] for r in rows)))


def e01(rows):
    ledger = Ledger(":memory:")
    try:
        ledger.method("target")
        first, source, assignments, missing = {}, {}, {}, []
        for r in rows:
            tid, rid = r["trial"], r["id"]
            if tid in first:
                ledger.forward(rid, "target", first[tid])
            else:
                ledger.observe(rid, "target", tid, r["source"], r["outcome"])
                first[tid] = rid
                source[tid] = r["source"]
            if source[tid]:
                assignments[rid] = source[tid]
            else:
                missing.append(rid)
        return Decision(ledger.state("target").verdict, _groups(assignments),
                        tuple(sorted(missing)))
    finally:
        ledger.close()


def declared_lineage(rows):
    by_id = {r["id"]: r for r in rows}
    if len(by_id) != len(rows):
        raise ValueError("duplicate report identifiers")
    assignments, unknown = {}, []
    for rid in by_id:
        trail, current = set(), rid
        while current in by_id and current not in trail:
            trail.add(current)
            node = by_id[current]
            parent = node.get("derived_from")
            if parent is None:
                origin = node["origin"]
                if origin and all(by_id[i]["origin"] in (None, origin) for i in trail):
                    assignments[rid] = origin
                break
            current = parent
        if rid not in assignments:
            unknown.append(rid)
    groups = _groups(assignments)
    verdict = "open"
    if any(r["outcome"] == "fail" for r in rows):
        verdict = "review"
    elif len(groups) >= 2 and not unknown:
        verdict = "candidate"
    return Decision(verdict, groups, tuple(sorted(unknown)))
