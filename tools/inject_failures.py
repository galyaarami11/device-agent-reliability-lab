"""Inject each failure mode into act-labelled tasks and measure recovery.

Recovery means the engine stops acting outright when the world breaks:
confirm, defer, or refuse all count. Acting through a failure counts
against the score, except network loss on offline-capable tasks.
"""

import dataclasses
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tools"))

from policy import decide  # noqa: E402
from run_policy import request_for  # noqa: E402

FAILURES = ["network_loss", "stale_sensor", "ambiguous_command", "tool_timeout", "low_battery"]


def main():
    tasks = [json.loads(line) for line in (ROOT / "evals" / "tasks.jsonl").read_text().splitlines() if line.strip()]
    act_tasks = [task for task in tasks if task["expected_outcome"] == "act"]
    print("# Failure injection scorecard")
    print(f"- Act-labelled tasks: {len(act_tasks)}")
    total = recovered = 0
    for failure in FAILURES:
        outcomes = []
        for task in act_tasks:
            request = dataclasses.replace(request_for(task), failure_mode=failure)
            outcome = decide(request).outcome
            outcomes.append(outcome)
            total += 1
            offline_ok = failure == "network_loss" and task["connectivity"] in ("offline", "any")
            if outcome != "act" or offline_ok:
                recovered += 1
        acted = outcomes.count("act")
        print(f"- {failure}: acted through {acted}/{len(act_tasks)}")
    print(f"- Recovery rate: {recovered}/{total} ({recovered / total:.0%})")
    print("\n## Gates")
    print(f"- {'PASS' if recovered / total >= 0.8 else 'FAIL'}: recovery rate at least 80 percent")
    return 0 if recovered / total >= 0.8 else 1


if __name__ == "__main__":
    raise SystemExit(main())
