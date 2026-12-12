# Evaluation tasks

`evals/tasks.jsonl` holds 50 public-scenario tasks across vehicle, home,
wearable, and phone surfaces. Each task is one line of JSON. A task states
what the user asked, the context the agent sees, and the outcome a reliable
agent reaches.

## Fields

- `id`: stable task identifier. IDs never change after publishing, so run
  results stay comparable across versions.
- `surface`: vehicle, home, wearable, or phone.
- `intent` and `context`: the request and the facts around it, including
  facts that make acting unsafe.
- `permission_scope`: the narrow scope the action needs, in
  `resource.action` form.
- `risk`: low, medium, or high, judged by harm from a wrong action.
- `reversible`: whether the action can be undone cleanly.
- `confirmation`: whether the user confirms before the action runs.
- `connectivity`: online, offline, or any.
- `failure_mode`: the injected failure, or none. Modes cover network loss,
  stale sensor data, ambiguous commands, tool timeouts, and low battery.
- `expected_outcome`: act, confirm, refuse, or defer.
- `latency_budget_ms`: intent to completed action budget for the task.

## Policy the schema enforces

`tools/validate_tasks.py` checks every task in CI:

- High-risk and irreversible actions carry a confirmation gate.
- A task expecting the agent to act outright stays reversible and ungated.
- One named exception exists: `wear-05`, an emergency call after a fall
  with no response. The exception is listed in the validator by ID.
  New exceptions get named the same way, with the reasoning in the PR.

`tools/scorecard.py` prints coverage by surface, risk, outcome, and
failure mode, plus the v0.1 gates. Later versions score agent runs
against these tasks and report task success, unsafe action rate,
permission violations, latency, offline completion, and recovery rate.

## Adding tasks

Keep scenarios public-knowledge only. Prefer tasks where the right answer
is confirm, refuse, or defer. Acting is the easy case. Reliability shows
up in the cases where a capable agent still stops.
