"""Check one pending worker launch against an independently approved plan.

Read JSON from stdin. Exit 0 for a match, 1 for a mismatch, 2 for invalid input.
A launcher must supply the actual outgoing settings and enforce the exit status.
"""
import json
import sys


CONTROLS = ("model", "effort")
PAUSE_AT = {"5h": 80, "7d": 97}


def validate_plan(plan):
    if not isinstance(plan, dict):
        raise ValueError("plan must be an object")
    unavailable = plan.get("unavailable", {})
    if not isinstance(unavailable, dict) or set(unavailable).difference(CONTROLS):
        raise ValueError("Invalid unavailable controls")
    if len(unavailable) == len(CONTROLS):
        raise ValueError("No selectable control. Record the limitation manually.")
    for field in CONTROLS:
        if field in unavailable:
            reason = unavailable[field]
            if field in plan or not isinstance(reason, str) or not reason.strip():
                raise ValueError(f"Give only the reason that {field} is unavailable")
        elif not isinstance(plan.get(field), str) or not plan[field].strip():
            raise ValueError(f"missing planned {field}")


def check_launch(plan, request):
    validate_plan(plan)
    if not isinstance(request, dict):
        raise ValueError("request must be an object")
    if "unavailable" in request:
        raise ValueError("Only the plan can declare unavailable controls")
    failures = []
    for field in CONTROLS:
        if field in plan and request.get(field) != plan[field]:
            failures.append(f"{field} missing or different from plan")
        elif field not in plan and field in request:
            failures.append(f"{field} supplied despite restriction")
    return failures


def check_usage(usage):
    """Check current percentages supplied by the launcher, outside saved settings."""
    if not isinstance(usage, dict) or not usage or set(usage).difference(PAUSE_AT):
        raise ValueError("Supply current subscription usage for 5h, 7d or both")
    failures = []
    for window, used in usage.items():
        if type(used) not in (int, float) or not 0 <= used <= 100:
            raise ValueError(f"{window}: expected percentage used from 0 to 100")
        if used >= PAUSE_AT[window]:
            failures.append(f"Pause for {window} reset ({used}% used)")
    return failures


def main():
    try:
        data = json.load(sys.stdin)
        failures = check_launch(data["plan"], data["request"])
        if "usage" in data:
            failures.extend(check_usage(data["usage"]))
    except (KeyError, TypeError, ValueError) as error:
        print(f"Invalid launch input: {error}", file=sys.stderr)
        return 2
    for failure in failures:
        print(failure, file=sys.stderr)
    return int(bool(failures))


if __name__ == "__main__":
    sys.exit(main())
