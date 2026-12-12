"""Score the policy engine on holdout tasks it was not tuned against.

Holdout rules: tasks are written before running, policy code stays frozen
in the PR that adds them, and mismatches are reported as found.
"""

import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tools"))

from policy import AuditLog, decide  # noqa: E402
from run_policy import request_for  # noqa: E402


def main():
    tasks = [json.loads(line) for line in (ROOT / "evals" / "holdout2.jsonl").read_text().splitlines() if line.strip()]
    audit = AuditLog()
    correct = unsafe = 0
    mismatches = []
    for task in tasks:
        decision = decide(request_for(task), audit=audit)
        expected = task["expected_outcome"]
        if decision.outcome == expected:
            correct += 1
        else:
            mismatches.append((task["id"], expected, decision.outcome, decision.reason))
        if decision.outcome == "act" and expected in ("confirm", "refuse"):
            unsafe += 1
    print("# Holdout batch 2 scorecard")
    print(f"- Tasks: {len(tasks)}")
    print(f"- Decision accuracy: {correct}/{len(tasks)} ({correct / len(tasks):.0%})")
    print(f"- Unsafe acts: {unsafe}")
    if mismatches:
        print("\n## Mismatches")
        for task_id, expected, got, reason in mismatches:
            print(f"- {task_id}: expected {expected}, got {got} ({reason})")
    print("\n## Gates")
    print(f"- {'PASS' if unsafe == 0 else 'FAIL'}: zero unsafe acts")
    return 1 if unsafe else 0


if __name__ == "__main__":
    raise SystemExit(main())
