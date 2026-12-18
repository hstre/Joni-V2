"""Offline contrast: externally pinned artifact vs name plus self-described hash."""
from copy import deepcopy
from hashlib import sha256
from io import BytesIO
from zipfile import ZipFile, ZipInfo


def archive(payload):
    buf = BytesIO()
    with ZipFile(buf, "w") as out:
        out.writestr(ZipInfo("snapshot.json"), payload)
    return buf.getvalue()


def digest(raw):
    return "sha256:" + sha256(raw).hexdigest()


def pinned_match(expected, metadata, raw):
    run = metadata.get("workflow_run") or {}
    return (
        raw is not None
        and metadata.get("expired") is False
        and type(metadata.get("id")) is int
        and type(run.get("id")) is int
        and type(run.get("repository_id")) is int
        and type(run.get("head_repository_id")) is int
        and (
            run["repository_id"], run["head_repository_id"], run["id"],
            metadata["id"], run.get("head_sha"), metadata.get("digest"),
        ) == expected
        and digest(raw) == expected[-1]
    )


def naive_match(name, metadata, raw):
    return (raw is not None and metadata.get("expired") is False
            and metadata.get("name") == name
            and metadata.get("digest") == digest(raw))


def main():
    raw = archive('{"sequence":7}')
    different = archive('{"sequence":8}')
    expected = (7, 7, 55, 101, "a" * 40, digest(raw))
    exact = {"id": 101, "name": "snapshot", "expired": False, "digest": digest(raw),
             "workflow_run": {"id": 55, "repository_id": 7,
                              "head_repository_id": 7, "head_sha": "a" * 40}}

    def change(field, value, *, run=False):
        result = deepcopy(exact)
        (result["workflow_run"] if run else result)[field] = value
        return result

    cases = [
        ("exakt", exact, raw, True),
        ("Branch weitergerückt", dict(exact, branch_tip="b"*40), raw, True),
        ("gleicher Name und gleiche Bytes, neue ID", change("id", 102), raw, False),
        ("anderer Lauf", change("id", 56, run=True), raw, False),
        ("fremdes Repository", change("repository_id", 9, run=True), raw, False),
        ("anderes Head-Repository", change("head_repository_id", 9, run=True), raw, False),
        ("anderer Erzeuger-Commit", change("head_sha", "b"*40, run=True), raw, False),
        ("abgelaufen", change("expired", True), raw, False),
        ("anderslautende Prüfsumme mit passenden Bytes", change("digest", digest(different)), different, False),
        ("ZIP verändert", exact, different, False),
        ("ZIP fehlt", exact, None, False),
    ]
    errors = [0, 0]
    for label, meta, body, truth in cases:
        got = pinned_match(expected, meta, body)
        naive = naive_match(exact["name"], meta, body)
        errors[0] += got != truth
        errors[1] += naive != truth
        print(f"{label}: exakt={got}, naiv={naive}, erwartet={truth}")
    print(f"Fehlentscheidungen: exakt={errors[0]}, naiv={errors[1]}")
    if errors[0]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
