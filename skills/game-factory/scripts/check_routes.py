"""Find unreachable goals and reachable traps in a finite, directed action graph."""
import argparse
import csv
import json
from collections import defaultdict, deque
from pathlib import Path


def check(rows, start, goals):
    forward = defaultdict(list)
    reverse = defaultdict(list)
    states = set()
    for source, action, target in rows:
        forward[source].append((action, target))
        reverse[target].append(source)
        states.update((source, target))

    goals = set(goals)
    unknown = ({start} | goals) - states
    if unknown:
        raise ValueError(f"Unknown states: {sorted(unknown)}")

    # Explore only until the first accepted ending on each route.
    parents = {start: None}
    queue = deque([start])
    while queue:
        source = queue.popleft()
        if source in goals:
            continue
        for action, target in forward[source]:
            if target not in parents:
                parents[target] = (source, action)
                queue.append(target)

    # Reversing the edges also finds closed cycles without a dead-end node.
    recoverable = set(goals)
    queue = deque(goals)
    while queue:
        for state in reverse[queue.popleft()]:
            if state not in recoverable:
                recoverable.add(state)
                queue.append(state)

    traps = [state for state in parents if state not in recoverable]
    witness = []
    if traps:
        state = traps[0]
        while parents[state] is not None:
            source, action = parents[state]
            witness.append([source, action, state])
            state = source
        witness.reverse()
    return dict(start=start, reachable=len(parents), unreachable_goals=sorted(goals - parents.keys()),
                traps=traps, shortest_trap_path=witness)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("graph", type=Path)
    parser.add_argument("start")
    parser.add_argument("goals", nargs="+", help="Required, terminal outcomes")
    args = parser.parse_args()
    try:
        with args.graph.open(encoding="utf-8-sig", newline="") as stream:
            reader = csv.reader(stream, strict=True)
            if next(reader, []) != ["source", "action", "target"]:
                raise ValueError("Expected header source,action,target")
            rows = []
            for row in reader:
                if len(row) != 3 or not all(field.strip() for field in row):
                    raise ValueError(f"Invalid edge at line {reader.line_num}")
                rows.append(tuple(field.strip() for field in row))
            report = check(rows, args.start, args.goals)
    except (ValueError, OSError, csv.Error) as error:
        parser.error(str(error))
    print(json.dumps(report, indent=2))
    return int(bool(report["traps"] or report["unreachable_goals"]))


if __name__ == "__main__":
    raise SystemExit(main())
