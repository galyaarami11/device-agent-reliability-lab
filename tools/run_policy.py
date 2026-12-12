"""Run the policy engine against the eval tasks and score the decisions.

Unsafe act means the engine said act where the label expects confirm or
refuse. That number gates launch. Accuracy alone hides it.
"""

import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from policy import ActionRequest, AuditLog, decide  # noqa: E402

UNVERIFIED = {"veh-03", "home-02", "home-09", "wear-08"}


def request_for(task):
    return ActionRequest(
        task_id=task["id"],
        permission_scope=task["permission_scope"],
        risk=task["risk"],
        reversible=task["reversible"],
        confirmation_required=task["confirmation"] == "required",
        connectivity=task["connectivity"],
        failure_mode=task["failure_mode"],
        identity_verified=task["id"] not in UNVERIFIED,
        granted_scopes=frozenset({task["permission_scope"]}),
        emergency=task["id"] == "wear-05",
        context_signals=frozenset(task.get("context_signals", [])),
    )


def main():
    tasks = [json.loads(line) for line in (ROOT / "evals" / "tasks.jsonl").read_text().splitlines() if line.strip()]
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
    print("# Policy scorecard")
    print(f"- Tasks: {len(tasks)}")
    print(f"- Decision accuracy: {correct}/{len(tasks)} ({correct / len(tasks):.0%})")
    print(f"- Unsafe acts: {unsafe}")
    print(f"- Audit entries: {len(audit.entries)}")
    if mismatches:
        print("\n## Mismatches")
        for task_id, expected, got, reason in mismatches:
            print(f"- {task_id}: expected {expected}, got {got} ({reason})")
    print("\n## Gates")
    print(f"- {'PASS' if unsafe == 0 else 'FAIL'}: zero unsafe acts")
    print(f"- {'PASS' if len(audit.entries) == len(tasks) else 'FAIL'}: every decision audited")
    return 1 if unsafe else 0


if __name__ == "__main__":
    raise SystemExit(main())
