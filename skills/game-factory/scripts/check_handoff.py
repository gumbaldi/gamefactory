"""Check that selected handoff files exist unchanged in a Git commit.

Run from the game root. Supply a revision and exact project-relative paths.
Read only. Exit 0 for byte matches, 1 for discrepancies, 2 for invalid input.
Filters and line ending conversions can produce differences. Inspect them.
"""
import argparse
from pathlib import Path
import subprocess
import sys


def git(*args):
    return subprocess.check_output(["git", "--literal-pathspecs", *args])


def check(revision, names):
    if git("rev-parse", "--show-prefix").strip():
        raise ValueError("Run from the game root")
    commit = git("rev-parse", "--verify", "--end-of-options", revision + "^{commit}").decode().strip()
    gaps = []
    for name in names:
        path = Path(name)
        if path.is_absolute() or ".." in path.parts or ".git" in path.parts or not path.parts:
            raise ValueError("Supply project-relative files")
        entry = git("ls-tree", "-z", commit, "--", path.as_posix())
        if not entry.startswith((b"100644 blob ", b"100755 blob ")):
            gaps.append(f"{name}: no regular file in commit")
        elif path.resolve() != Path.cwd() / path or not path.is_file():
            gaps.append(f"{name}: missing locally or linked")
        elif git("hash-object", "--no-filters", "--", path.as_posix()).strip() != entry.split()[2]:
            gaps.append(f"{name}: working bytes differ from commit")
    print(f"{commit} checked {len(names)} files, {len(gaps)} discrepancies")
    for gap in gaps[:5]:
        print(gap)
    return int(bool(gaps))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("revision")
    parser.add_argument("files", nargs="+")
    args = parser.parse_args()
    try:
        sys.exit(check(args.revision, args.files))
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        parser.error(str(error))
