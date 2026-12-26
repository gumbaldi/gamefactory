"""Read selected Markdown sections or verify their delivery against trusted tool output."""
import argparse
from pathlib import Path
import re
import sys

from check_docs import Failure, PAGES, headings, read, split_header, without_code


def section(root, ref):
    name, _, anchor = ref.partition("#")
    path = (root / name).resolve()
    if (not anchor or not ref.isprintable() or Path(name).is_absolute()
            or root not in path.parents or path.suffix.lower() not in PAGES or not path.is_file()):
        raise Failure(f"expected a local Markdown file and heading: {ref}")
    _, lines, _ = split_header(read(path))
    marks = list(headings(without_code(lines)))
    for i, (start, slug) in enumerate(marks):
        if slug == anchor:
            end = marks[i + 1][0] if i + 1 < len(marks) else len(lines)
            return f"--- {ref} ---\n" + "\n".join(lines[start:end]).rstrip() + "\n"
    raise Failure(f"heading not found: {ref}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="base folder for all paths")
    parser.add_argument("--check", action="store_true",
                        help="compare required sections with this task's delivered reader output on stdin")
    parser.add_argument("required", nargs="+", metavar="PAGE.md#anchor",
                        help="read through the next heading, excluding subsections")
    args = parser.parse_args()
    try:
        root = args.root.resolve()
        blocks = {ref: section(root, ref) for ref in args.required}
        if not args.check:
            sys.stdout.write("".join(blocks.values()))
            return 0
        # Compare whole sections. A revoked final line can leave a valid prefix.
        delivered = {}
        for block in re.split(r"(?m)(?=^--- .+?#.+ ---$)", sys.stdin.read()):
            header, _, _ = block.partition("\n")
            delivered.setdefault(header, set()).add(block.rstrip())
        missing = [ref for ref, block in blocks.items()
                   if delivered.get(f"--- {ref} ---") != {block.rstrip()}]
        if missing:
            print("Missing, incomplete or changed: " + ", ".join(missing), file=sys.stderr)
            return 1
        print(f"Matched {len(blocks)} sections in supplied output. Application unverified.")
        return 0
    except (Failure, OSError, RuntimeError, UnicodeError) as error:
        print(error, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
