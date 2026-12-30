"""Read local session counters for one project. No hooks, network or saved state."""
import argparse
from collections import Counter, defaultdict
from datetime import date, datetime, timezone
import json
import os
from pathlib import Path
import re


def records(path, warnings, markers):
    try:
        with path.open("rb") as stream:
            for line in stream:
                # Avoid decoding large tool outputs and images unrelated to counters.
                if len(line) > 1024 and not any(marker in line for marker in markers):
                    continue
                try:
                    row = json.loads(line)
                    if isinstance(row, dict):
                        yield row
                    else:
                        warnings["invalid rows"] += 1
                except (ValueError, RecursionError):
                    warnings["invalid rows"] += 1
    except OSError:
        warnings["unreadable files"] += 1


def label(value):
    return re.sub(r"[^a-zA-Z0-9._/?-]", "_", str(value or "?"))[:80]


def number(value):
    if type(value) is not int or value < 0:
        raise ValueError
    return value


def in_range(row, since):
    if since is None:
        return True
    stamp = datetime.fromisoformat(row["timestamp"].replace("Z", "+00:00"))
    return stamp.astimezone(timezone.utc).date() >= since


def codex(path, project, since, samples, warnings):
    rows = records(path, warnings, (b'"session_meta"', b'"turn_context"', b'"token_count"', b'"token_usage_record"'))
    header = next(rows, {})
    meta = header.get("payload")
    if header.get("type") != "session_meta" or not isinstance(meta, dict) or meta.get("cwd") != project:
        return
    session = meta.get("id") or meta.get("session_id")
    if not isinstance(session, str) or not session:
        warnings["missing session IDs"] += 1
        return
    source = meta.get("source")
    sub = source.get("subagent") if isinstance(source, dict) else None
    role = "main"
    if isinstance(sub, dict) and "other" in sub:
        role = "system"
    elif sub or meta.get("parent_thread_id"):
        role = "worker"
    model = effort = None
    # New logs carry response IDs and the model that actually served the request.
    # Older logs have only cumulative snapshots. Never sum the two streams.
    responses, snapshots, issues = {}, {}, Counter()
    previous = 0
    recorded = False
    for row in rows:
        item = row.get("payload")
        if not isinstance(item, dict):
            continue
        kind = row.get("type")
        if kind == "turn_context":
            model, effort = item.get("model"), item.get("effort")
        try:
            if kind == "token_usage_record":
                if item.get("thread_id") != session:
                    continue
                recorded = True
                if not in_range(row, since):
                    continue
                response = item["response_id"]
                if not isinstance(response, str) or not response:
                    raise ValueError
                key = ("Codex", session, response)
                target, usage, actual = responses, item["usage"], item.get("model")
            elif kind == "event_msg" and item.get("type") == "token_count" and item.get("info"):
                info = item["info"]
                total = number(info["total_token_usage"]["total_tokens"])
                if total <= previous:
                    if total < previous:
                        issues["decreasing counters skipped"] += 1
                    continue
                delta, previous = total - previous, total
                if not in_range(row, since):
                    continue
                usage = info["last_token_usage"]
                if delta != number(usage["total_tokens"]):
                    issues["counter gaps (only last sample counted)"] += 1
                key = ("Codex", session, total)
                target, actual = snapshots, model
            else:
                continue
            cached = number(usage.get("cached_input_tokens", 0))
            fresh = number(number(usage["input_tokens"]) - cached)
            target[key] = (role, label(actual), label(effort), session, fresh, cached,
                           number(usage["output_tokens"]))
        except (KeyError, TypeError, ValueError, AttributeError):
            counter = warnings if kind == "token_usage_record" else issues
            counter["incomplete Codex samples"] += 1
    if recorded:
        samples.update(responses)
        if len(snapshots) > len(responses):
            warnings["logs with fewer response records than snapshots"] += 1
    else:
        samples.update(snapshots)
        warnings.update(issues)


def claude(path, project, since, samples, warnings):
    for row in records(path, warnings, (b'"assistant"',)):
        if row.get("type") != "assistant" or row.get("cwd") != project:
            continue
        try:
            message = row["message"]
            if message.get("model") == "<synthetic>" or not in_range(row, since):
                continue
            usage = message["usage"]
            request = message.get("id") or row.get("requestId")
            if not isinstance(request, str) or not request:
                raise ValueError
            key = ("Claude", request)
            role = "worker" if row.get("agentId") or row.get("isSidechain") else "main"
            session = str(row.get("agentId") or row.get("sessionId") or path.stem)
            fresh = number(usage["input_tokens"]) + number(usage.get("cache_creation_input_tokens", 0))
            cached = number(usage.get("cache_read_input_tokens", 0))
            output = number(usage["output_tokens"])
            # One response can span many content blocks with evolving counters.
            if key not in samples or samples[key][-1] <= output:
                samples[key] = (role, label(message.get("model")), label(row.get("perTurnEffort")
                                or row.get("effort")), session, fresh, cached, output)
        except (KeyError, TypeError, ValueError, AttributeError):
            warnings["incomplete Claude samples"] += 1


def report(project, since, sessions, codex_home, claude_home):
    samples, warnings = {}, Counter()
    for path in sorted((codex_home / "sessions").rglob("*.jsonl")):
        codex(path, project, since, samples, warnings)
    directory = claude_home / "projects" / re.sub("[^a-zA-Z0-9]", "-", project)
    for path in sorted(directory.rglob("*.jsonl")):
        claude(path, project, since, samples, warnings)

    groups = defaultdict(Counter)
    ids = defaultdict(set)
    totals = Counter()
    for key, (role, model, effort, session, fresh, cached, output) in samples.items():
        group = (key[0], role, model, effort)
        if sessions:
            group += (label(session),)
        ids[group].add(session)
        counts = dict(samples=1, fresh=fresh, cached=cached, output=output)
        groups[group].update(counts)
        totals.update(counts)
    print("Project activity |", project, "|", "since " + str(since) + " UTC" if since else "all local dates")
    print("Token counts only. No subscription, price or quality estimate.")
    if groups:
        headings = ["Source", "Role", "Model", "Effort"] + (["Session"] if sessions else [])
        print(*headings, "IDs", "Samples", "New input", "Cache reads", "Output", sep="\t")
        for group, counts in sorted(groups.items()):
            print(*group, len(ids[group]), counts["samples"], counts["fresh"], counts["cached"],
                  counts["output"], sep="\t")
        print("Total:", totals["fresh"], "new input +", totals["cached"], "cache reads +",
              totals["output"], "output =", sum(totals.values()) - totals["samples"], "tokens")
    else:
        print("No matching usage samples found.")
    for issue, count in sorted(warnings.items()):
        print("Warning:", issue, count)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path, help="exact project working directory")
    parser.add_argument("--since", type=date.fromisoformat, help="first UTC date (YYYY-MM-DD)")
    parser.add_argument("--sessions", action="store_true", help="split rows by session or worker ID")
    args = parser.parse_args()
    if not args.project.is_dir():
        parser.error("project must be a directory")
    report(str(args.project.resolve()), args.since, args.sessions,
           Path(os.getenv("CODEX_HOME") or Path.home() / ".codex"),
           Path(os.getenv("CLAUDE_CONFIG_DIR") or Path.home() / ".claude"))
