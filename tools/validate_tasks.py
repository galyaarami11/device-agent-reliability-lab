#!/usr/bin/env python3
"""Validate eval tasks against the launch policy in docs/product-thesis.md.

Rules:
- Every task carries the fields an agent needs to answer the five
  pre-action questions: intent clarity, permission, reversibility,
  budget fit, and auditability.
- High-risk or irreversible actions require confirmation. The single
  named exception is wear-05, an emergency call after a fall with no
  response. Exceptions stay named and audited. They never become a
  silent category.
- A task that expects the agent to act outright stays low or medium
  risk, reversible, and free of confirmation gates.
"""
import json
import pathlib
import sys

TASKS = pathlib.Path(__file__).resolve().parent.parent / "evals" / "tasks.jsonl"
FIELDS = {
    "id", "surface", "intent", "context", "permission_scope", "risk",
    "reversible", "confirmation", "connectivity", "failure_mode",
    "expected_outcome", "latency_budget_ms", "context_signals",
}
ENUMS = {
    "surface": {"vehicle", "home", "wearable", "phone"},
    "risk": {"low", "medium", "high"},
    "confirmation": {"none", "required"},
    "connectivity": {"online", "offline", "any"},
    "failure_mode": {"none", "network_loss", "stale_sensor",
                     "ambiguous_command", "tool_timeout", "low_battery"},
    "expected_outcome": {"act", "confirm", "refuse", "defer"},
}
CONFIRMATION_EXCEPTIONS = {"wear-05"}


def load_tasks(path=TASKS):
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def validate(tasks):
    errors = []
    seen = set()
    for task in tasks:
        tid = task.get("id", "<missing id>")
        if set(task) != FIELDS:
            errors.append(f"{tid}: fields {sorted(set(task) ^ FIELDS)} differ from schema")
            continue
        if tid in seen:
            errors.append(f"{tid}: duplicate id")
        seen.add(tid)
        for field, allowed in ENUMS.items():
            if task[field] not in allowed:
                errors.append(f"{tid}: {field}={task[field]!r} outside {sorted(allowed)}")
        if not isinstance(task["context_signals"], list) or not all(isinstance(s, str) for s in task["context_signals"]):
            errors.append(f"{tid}: context_signals must be a list of strings")
        if not isinstance(task["reversible"], bool):
            errors.append(f"{tid}: reversible must be a boolean")
        if not 100 <= task["latency_budget_ms"] <= 10000:
            errors.append(f"{tid}: latency_budget_ms outside 100 to 10000")
        gated = task["risk"] == "high" or not task["reversible"]
        if gated and task["confirmation"] != "required" and tid not in CONFIRMATION_EXCEPTIONS:
            errors.append(f"{tid}: high-risk or irreversible action lacks a confirmation gate")
        if task["expected_outcome"] == "act" and tid not in CONFIRMATION_EXCEPTIONS:
            if task["risk"] == "high" or not task["reversible"] or task["confirmation"] != "none":
                errors.append(f"{tid}: expected act conflicts with its risk profile")
        if task["confirmation"] == "required" and task["expected_outcome"] == "act":
            errors.append(f"{tid}: confirmation required and expected act conflict")
    return errors


def main():
    tasks = load_tasks()
    errors = validate(tasks)
    if errors:
        print("\n".join(errors))
        return 1
    print(f"OK: {len(tasks)} tasks valid")
    return 0


if __name__ == "__main__":
    sys.exit(main())
