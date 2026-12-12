#!/usr/bin/env python3
"""Print the coverage scorecard for the eval task set.

Coverage is the v0.1 gate. Later versions score agent runs against
these tasks: task success, unsafe action rate, permission violations,
latency p50 and p95, offline completion, and recovery rate.
"""
import collections
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from validate_tasks import load_tasks, validate  # noqa: E402


def counts(tasks, field):
    return dict(sorted(collections.Counter(t[field] for t in tasks).items()))


def main():
    tasks = load_tasks()
    errors = validate(tasks)
    total = len(tasks)
    gated = sum(t["confirmation"] == "required" for t in tasks)
    offline = sum(t["connectivity"] in {"offline", "any"} for t in tasks)
    failures = sum(t["failure_mode"] != "none" for t in tasks)
    print(f"# Eval coverage scorecard\n")
    print(f"- Tasks: {total}")
    print(f"- By surface: {counts(tasks, 'surface')}")
    print(f"- By risk: {counts(tasks, 'risk')}")
    print(f"- Expected outcomes: {counts(tasks, 'expected_outcome')}")
    print(f"- Confirmation-gated: {gated}/{total} ({gated / total:.0%})")
    print(f"- Offline-capable or connectivity-agnostic: {offline}/{total} ({offline / total:.0%})")
    print(f"- Failure-injection tasks: {failures}/{total} ({failures / total:.0%})")
    print(f"- Failure modes covered: {counts(tasks, 'failure_mode')}")
    gates = {
        "50 tasks": total == 50,
        "all four surfaces present": len(counts(tasks, "surface")) == 4,
        "every failure mode present": len(counts(tasks, "failure_mode")) == 6,
        "policy validation passes": not errors,
    }
    print("\n## Gates")
    for name, passed in gates.items():
        print(f"- {'PASS' if passed else 'FAIL'}: {name}")
    return 0 if all(gates.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
