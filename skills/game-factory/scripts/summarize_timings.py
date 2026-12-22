"""Summarize raw timing observations in milliseconds by run and metric."""
import argparse
import csv
import json
import math
from collections import defaultdict
from pathlib import Path
from statistics import median


def summarize(path, budgets):
    series = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.reader(stream, strict=True)
        if next(rows, []) != ["run", "metric", "ms"]:
            raise ValueError("Expected header run,metric,ms")
        for row in rows:
            if len(row) != 3:
                raise ValueError(f"Expected three columns at line {rows.line_num}")
            run, metric, raw = (part.strip() for part in row)
            value = float(raw)
            if not run or not metric or not math.isfinite(value) or value < 0:
                raise ValueError(f"Invalid observation at line {rows.line_num}")
            series[run, metric].append(value)
    if not series:
        raise ValueError("No observations")
    unknown = set(budgets) - {metric for _, metric in series}
    if unknown:
        raise ValueError(f"Unknown budget metrics {sorted(unknown)}")
    output = []
    for (run, metric), samples in sorted(series.items()):
        samples.sort()
        n = len(samples)
        record = dict(run=run, metric=metric, n=n, median_ms=median(samples),
                      p95_ms=samples[math.ceil(0.95 * n) - 1],
                      p99_ms=samples[math.ceil(0.99 * n) - 1], max_ms=samples[-1])
        if metric in budgets:
            limit = budgets[metric]
            record.update(budget_ms=limit, over_budget=sum(x > limit for x in samples))
        output.append(record)
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--budget", action="append", default=[], metavar="METRIC=MS")
    args = parser.parse_args()
    budgets = {}
    try:
        for option in args.budget:
            metric, value = option.split("=", 1)
            limit = float(value)
            if not metric.strip() or metric in budgets or not math.isfinite(limit) or limit <= 0:
                raise ValueError(f"Invalid or duplicate budget {option}")
            budgets[metric] = limit
        print(json.dumps(summarize(args.csv, budgets), indent=2, allow_nan=False))
    except (ValueError, OSError, csv.Error) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
