"""Check the knowledge pages of a project: dead links, unreachable and overlong pages.

python3 check_docs.py [INDEX] [--state FILE] [--root FOLDER]
                      [--state-words N] [--index-words N]

INDEX is the entry page, by default docs/index.md. Reads only, never writes, needs only
the Python standard library.

Reported:
  dead link        a relative link or image whose file, folder or heading anchor is missing,
                   or differs in upper and lower case
  outside          a link that leads out of the project folder; it is not opened
  unreachable      a Markdown page in the folder of INDEX (with subfolders) that no chain
                   of links from INDEX reaches; hidden folders and node_modules are skipped
  too long         the index over --index-words (default 800) or the state page over
                   --state-words (default 300); 0 switches a limit off
  no description   a page without "description" in its header while other pages have one
                   (index.md files need none)

The state page is --state, by default state.md beside INDEX if there is one. The project
folder is --root, by default the nearest folder above INDEX with a .git entry, else the
folder of INDEX. A link that starts with "/" counts from the project folder. A link to a
folder reaches its index.md or README.md. Code blocks, code spans and comments are
ignored.

Not checked: whether the content is true or current, whether two pages say the same or
contradict each other, web addresses, and links written as HTML tags.

Exit codes: 0 nothing found, 2 bad input or nothing to check, 6 findings.
"""
import argparse
import os
from pathlib import Path
import re
import sys
from urllib.parse import unquote

OK, BAD_INPUT, FINDINGS = 0, 2, 6
PAGES = (".md", ".markdown")
DEFINITION = re.compile(r"^ {0,3}\[([^\]^][^\]]*)\]:\s*(<[^>]*>|\S+)")
HEADING = re.compile(r"^ {0,3}#{1,6}\s+(.*?)(?:\s+#+)?\s*$")


class Failure(Exception):
    pass


def read(path):
    try:
        return path.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError) as error:
        raise Failure("cannot read %s: %s" % (path, error))


def split_header(text):
    """Return (header lines, body lines, number of the first body line)."""
    lines = text.splitlines()
    if lines and lines[0].strip() == "---":
        for number in range(1, len(lines)):
            if lines[number].strip() == "---":
                return lines[1:number], lines[number + 1:], number + 2
    return [], lines, 1


def without_code(lines):
    """Blank fenced and indented code blocks and HTML comments, keeping the line numbers."""
    fence, comment, listed, previous_blank, indented = "", False, False, True, False
    result = []
    for line in lines:
        if fence:
            if re.match(r"^\s*%s{%d,}\s*$" % (fence[0], len(fence)), line):
                fence = ""
            result.append("")
            continue
        opening = None if comment else re.match(r"^\s*(`{3,}(?=[^`]*$)|~{3,})", line)
        if opening:
            fence = opening.group(1)
            result.append("")
            previous_blank = False
            continue
        if line.startswith(("    ", "\t")) and line.strip() and not listed:
            indented = indented or previous_blank
        elif line.strip():
            indented = False
            if not line[0].isspace():
                listed = bool(re.match(r"([-*+]|\d+[.)])\s", line))
        previous_blank = not line.strip()
        if indented:
            result.append("")
            continue
        kept, rest = "", line
        while rest:
            if comment:
                _, end, rest = rest.partition("-->")
                comment = not end
            else:
                before, start, rest = rest.partition("<!--")
                kept += before
                comment = bool(start)
        result.append(kept)
    return result


def target_at(line, start):
    """Read the destination of "](" at start; brackets inside it may be paired."""
    rest = line[start:].lstrip()
    if rest.startswith("<"):
        return rest[1:].partition(">")[0]
    depth = 0
    for position, character in enumerate(rest):
        if character.isspace() or (character == ")" and not depth):
            return rest[:position]
        depth += {"(": 1, ")": -1}.get(character, 0)
    return ""


def links(body, first):
    """Return [(line number, destination, counts for reaching a page)]."""
    lines = [re.sub(r"(`+)(?!`).*?(?<!`)\1(?!`)", "", line) for line in without_code(body)]
    definitions = {}
    for number, line in enumerate(lines):
        match = DEFINITION.match(line)
        if match:
            label = " ".join(match.group(1).lower().split())
            definitions.setdefault(label, (first + number, match.group(2).strip("<>")))
            lines[number] = ""
    found, used = [], set()
    for number, line in enumerate(lines):
        for match in re.finditer(r"\]\(", line):
            found.append((first + number, target_at(line, match.end()), True))
        for text, label in re.findall(r"\[([^\[\]]*)\](?:\[([^\[\]]*)\])?", line):
            used.add(" ".join((label or text).lower().split()))
    # A definition nobody uses shows no link, so it reaches nothing.
    found += [(line, target, label in used) for label, (line, target) in definitions.items()]
    return found


def headings(lines):
    """Yield zero-based heading starts and Git-style anchors in the visible body."""
    seen = {}
    for number, line in enumerate(lines):
        match = HEADING.match(line)
        if match:
            title = match.group(1)
        elif number and re.match(r"^ {0,3}(=+|-+)\s*$", line) and lines[number - 1].strip() \
                and not re.match(r"\s*([-*+#>|]|\d+[.)])", lines[number - 1]):
            title = lines[number - 1].strip()
        else:
            continue
        title = re.sub(r"!?\[([^\]]*)\](\([^)]*\)|\[[^\]]*\])", r"\1", title)
        title = re.sub(r"<[^>]*>", "", title)
        title = re.sub(r"(?<!\w)_+|_+(?!\w)", "", title)
        slug = re.sub(r"[^\w\- ]", "", title.lower()).replace(" ", "-")
        anchor = slug
        while anchor in seen:
            seen[slug] += 1
            anchor = f"{slug}-{seen[slug]}"
        seen[anchor] = 0
        yield number if match else number - 1, anchor


def anchors(path):
    """Heading anchors as common Git hosts build them, plus explicit id and name tags."""
    lines = without_code(split_header(read(path))[1])
    found = {slug for _, slug in headings(lines)}
    for line in lines:
        found.update(re.findall(r"<a\s[^>]*(?:id|name)=[\"']([^\"']+)", line))
    return found


def inside(path, root):
    return path == root or root in path.parents


def exact_case(path, root):
    """True if every part below root is spelled as on disk, also on systems that ignore case."""
    current = root
    for part in path.relative_to(root).parts:
        if part not in os.listdir(current):
            return False
        current = current / part
    return True


def resolve(page, target, root):
    """Return (kind of finding or None, file or folder, anchor) for one local destination."""
    target, _, anchor = target.partition("#")
    target = unquote(target.partition("?")[0])
    if not target:
        return None, page, unquote(anchor)
    base = root / target.lstrip("/") if target.startswith("/") else page.parent / target
    named = Path(os.path.normpath(str(base)))
    if not inside(named, root) or not inside(named.resolve(), root):
        return "outside", None, ""
    if not base.exists() or not exact_case(named, root):
        return "dead link", None, ""
    return None, named, unquote(anchor)


def words(path):
    text = "\n".join(split_header(read(path))[1])
    text = re.sub(r"\]\([^)]*\)", "] ", text)
    return sum(1 for token in text.split() if re.search(r"\w", token))


def tree(folder, root):
    found = []
    for current, folders, files in os.walk(folder):
        folders[:] = sorted(f for f in folders if not f.startswith(".") and f != "node_modules")
        found += [Path(current) / name for name in sorted(files)
                  if name.lower().endswith(PAGES)]
    return [path for path in found if inside(path.resolve(), root) and path.is_file()]


def check(index, state, root, state_words, index_words):
    """Return (findings, number of pages looked at)."""
    name = lambda path: path.relative_to(root).as_posix()
    findings, known = [], {}
    pages = tree(index.parent, root)
    reached, queue = {index}, [index]
    others = [page for page in pages if page != index]
    while queue or others:
        from_index = bool(queue)
        page = queue.pop(0) if queue else others.pop(0)
        if not from_index and page in reached:
            continue
        _, body, first = split_header(read(page))
        for line, target, reaches in links(body, first):
            if not target or target.startswith("//") or re.match(r"[A-Za-z][\w+.-]+:", target):
                continue
            kind, path, anchor = resolve(page, target, root)
            if not kind and anchor and path.is_file() and path.suffix.lower() in PAGES:
                if path not in known:
                    known[path] = anchors(path)
                if anchor not in known[path]:
                    kind = "dead link"
            if kind:
                findings.append("%s:%d: %s: %s" % (name(page), line, kind, target))
            if not path or not reaches or not from_index:
                continue
            if path.is_dir():
                entry = [path / n for n in ("index.md", "README.md") if (path / n).is_file()]
                path = entry[0] if entry else path
            if (path.is_file() and path.suffix.lower() in PAGES and path not in reached
                    and inside(path.resolve(), root)):
                reached.add(path)
                queue.append(path)
    findings += ["%s: unreachable: no chain of links from %s" % (name(page), name(index))
                 for page in pages if page not in reached]
    for page, limit in ((index, index_words), (state, state_words)):
        if page and limit and words(page) > limit:
            findings.append("%s: too long: %d words, limit %d" % (name(page), words(page), limit))
    described = {page: any(re.match(r"description:\s*\S", line)
                           for line in split_header(read(page))[0])
                 for page in pages if page.name != "index.md" and page != index}
    if any(described.values()):
        findings += ["%s: no description: other pages have one" % name(page)
                     for page, has in described.items() if not has]
    return findings, len(reached | set(pages))


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("index", nargs="?", default="docs/index.md", type=Path)
    parser.add_argument("--state", type=Path, help="page with the current state")
    parser.add_argument("--root", type=Path, help="project folder")
    parser.add_argument("--state-words", type=int, default=300)
    parser.add_argument("--index-words", type=int, default=800)
    args = parser.parse_args()
    try:
        if min(args.state_words, args.index_words) < 0:
            raise Failure("a word limit cannot be negative")
        if not args.index.is_file():
            raise Failure("no index page at %s" % args.index)
        index = Path(os.path.abspath(args.index))
        if args.root:
            root = Path(os.path.abspath(args.root))
        else:
            root = next((folder for folder in index.parents if (folder / ".git").exists()),
                        index.parent)
        state = args.state or index.parent / "state.md"
        if args.state and not state.is_file():
            raise Failure("no state page at %s" % state)
        state = Path(os.path.abspath(state)) if state.is_file() else None
        # Compare resolved paths, so that a linked project folder does not count as outside.
        real = root.resolve()
        index = index.parent.resolve() / index.name
        state = state and state.parent.resolve() / state.name
        root = real
        for page in (index, state):
            if page and not (inside(page, root) and inside(page.resolve(), root)):
                raise Failure("%s is not inside the project folder %s" % (page, root))
        if not read(index).strip():
            raise Failure("nothing to check: %s is empty" % args.index)
        findings, count = check(index, state, root, args.state_words, args.index_words)
    except (Failure, OSError) as error:
        print("check_docs: %s" % error, file=sys.stderr)
        return BAD_INPUT
    for finding in findings:
        print(finding)
    print("%d pages checked, %d findings" % (count, len(findings)))
    return FINDINGS if findings else OK


if __name__ == "__main__":
    sys.exit(main())
