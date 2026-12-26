"""Compare expected uses, runtime observations and reviews. See RECORDS.md."""
import argparse
import json
import sys


METHODS = ("view", "play", "listen", "test")
RESULTS = ("passed", "failed", "temporary", "open")


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate key {key!r}")
        result[key] = value
    return result


def text(value, field):
    if (not isinstance(value, str) or value != value.strip()
            or value.casefold() in ("", "-", "unknown", "tbd")):
        raise ValueError(f"expected nonempty {field}")
    return value


def fields(row, names):
    if not isinstance(row, dict) or set(row) != set(names.split()):
        raise ValueError(f"expected fields: {names}")


def compare(data):
    fields(data, "build expected observed_build observed reviews")
    build = text(data["build"], "build")
    expected = data["expected"]
    if not isinstance(expected, dict) or not expected:
        raise ValueError("expected at least one use")
    if not isinstance(data["observed"], list) or not isinstance(data["reviews"], list):
        raise ValueError("observed and reviews must be arrays")

    required = {}
    for uid, item in expected.items():
        text(uid, "use ID")
        fields(item, "owner checks")
        text(item["owner"], f"owner for {uid}")
        checks = item["checks"]
        if not isinstance(checks, dict) or not checks:
            raise ValueError(f"expected checks for {uid}")
        for check, method in checks.items():
            text(check, "check")
            if method not in METHODS:
                raise ValueError(f"invalid required method for {uid} / {check}")
            required[uid, check] = method

    observed = set()
    for uid in data["observed"]:
        text(uid, "observed ID")
        if uid in observed:
            raise ValueError(f"duplicate observation ID {uid}")
        observed.add(uid)

    gaps = []
    if text(data["observed_build"], "observed build") != build:
        gaps.append("observations from a different build")
    gaps.extend(f"{uid}: unseen" for uid in sorted(expected.keys() - observed))
    gaps.extend(f"{uid}: unplanned" for uid in sorted(observed - expected.keys()))

    reviewed = set()
    for row in data["reviews"]:
        fields(row, "id check build method reviewer result evidence")
        for field, value in row.items():
            text(value, field)
        key = row["id"], row["check"]
        label = " / ".join(key)
        if key in reviewed:
            raise ValueError(f"duplicate review for {label}")
        reviewed.add(key)
        if row["method"] not in METHODS or row["result"] not in RESULTS:
            raise ValueError(f"invalid method or result for {label}")
        if key not in required:
            gaps.append(f"{label}: unexpected review")
        elif row["method"] != required[key]:
            gaps.append(f"{label}: needs {required[key]}")
        if row["build"] != build:
            gaps.append(f"{label}: stale review")
        if row["result"] != "passed":
            gaps.append(f"{label}: {row['result']}")

    for uid, check in sorted(required.keys() - reviewed):
        gaps.append(f"{uid} / {check}: no review")
    return gaps


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--all", action="store_true", help="Print all gaps for a local report")
    args = parser.parse_args()
    try:
        gaps = compare(json.load(sys.stdin, object_pairs_hook=unique_object))
    except ValueError as error:
        print(f"Invalid coverage input: {error}", file=sys.stderr)
        return 2
    for gap in gaps if args.all else gaps[:5]:
        print(gap)
    if not args.all and len(gaps) > 5:
        print(f"{len(gaps)} gaps in total. Use --all for the full report.")
    return int(bool(gaps))


if __name__ == "__main__":
    sys.exit(main())
