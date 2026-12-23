"""Validate one game review record or compare two runs. Requires Python 3."""
import argparse
import json
from pathlib import Path


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate field {key}")
        result[key] = value
    return result


def fields(obj, names, where):
    if not isinstance(obj, dict) or set(obj) != set(names.split()):
        raise ValueError(f"{where} requires exactly these fields: {names}")


def label(value, where):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{where} requires nonempty text")


def read(path):
    data = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)
    fields(data, "build profile findings", path)
    label(data["build"], "build")
    profile = data["profile"]
    fields(profile, "game goal environment categories", "profile")
    for key in ("game", "goal", "environment"):
        label(profile[key], key)
    rows = profile["categories"]
    results = data["findings"]
    if not isinstance(rows, dict) or not rows or not isinstance(results, dict) or rows.keys() != results.keys():
        raise ValueError("Categories and findings must contain the same nonempty set of names")
    for key, test in rows.items():
        label(key, "Category name")
        fields(test, "test target", key)
        for value in test.values():
            label(value, key)
        result = results[key]
        fields(result, "score evidence", key)
        label(result["evidence"], key)
        score = result["score"]
        if score is not None and (type(score) is not int or score not in range(11)):
            raise ValueError(f"{key} requires an integer from 0 to 10 or null")
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    parser.add_argument("new", nargs="?", type=Path)
    args = parser.parse_args()
    try:
        first = read(args.run)
        last = read(args.new) if args.new else first
    except (OSError, ValueError) as error:
        parser.error(str(error))
    if first["profile"] != last["profile"]:
        parser.error("Profiles differ. These runs cannot be compared.")
    print(first["build"], "→ " + last["build"] if args.new else "")
    for key, result in last["findings"].items():
        old = first["findings"][key]
        a, b = old["score"], result["score"]
        if args.new:
            trend = "no comparison" if None in (a, b) else (
                "increased" if b > a else "decreased" if b < a else "unchanged")
            print(key, "·", trend, "· previous", a if a is not None else "open", old["evidence"])
        print(key, "·", b if b is not None else "open", result["evidence"])


if __name__ == "__main__":
    main()
