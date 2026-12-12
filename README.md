# Device Agent Reliability Lab

An open evaluation and policy harness for AI agents on real devices: voice,
tool use, permissions, offline fallback, latency, and failure recovery.

A wrong answer in chat costs trust. A wrong action in a car, home, or
wearable can unlock a door, send a message, drain a battery, or distract a
driver. Model quality is one input. Reliability is the product.

Run the scorecards from any browser, including iPhone Safari:

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/galyaarami11/device-agent-reliability-lab/blob/main/demo.ipynb)

## What this measures

- Task success rate by scenario and device class.
- Unsafe action rate, with a target of zero irreversible actions without
  confirmation.
- Permission violation rate, with a target of zero.
- Latency p50 and p95 from intent to completed action.
- Offline completion rate for tasks classified as on-device.
- Recovery rate after injected failures: network loss, stale sensor data,
  ambiguous voice command, tool timeout, low battery.
- Cost per successful task across local, hybrid, and cloud routing.

## Results

Measured Dec 12, 2026, policy engine v1 against public scenarios.

| Scorecard | Result | Command |
|---|---|---|
| Labelled tasks, 50 | 50/50 decisions match labels | `python3 tools/run_policy.py` |
| Holdout tasks, 30 | 29/30 before actor policy, 30/30 after | `python3 tools/run_holdout.py` |
| Unsafe acts | 0 across 80 tasks | both runners |
| Failure injection, 65 runs | 63/65 recovery, 97 percent | `python3 tools/inject_failures.py` |
| Audit coverage | 50/50 decisions logged with reasons | `python3 tools/run_policy.py` |

Holdout tasks were written after the policy rules froze. The one miss, a
child voice ordering a game console, is fixed and named in the PR history.
The holdout set is now a regression set. Fresh holdout tasks come before
the next accuracy claim.

## Quick start

```bash
python3 tools/validate_tasks.py
python3 tools/run_policy.py
python3 tools/run_holdout.py
python3 tools/inject_failures.py
python3 -m pytest tests -q
```

## Status

Week 1 core is live: product thesis, 80 evaluation tasks, policy engine,
failure injection, holdout scoring. Next: Android client with adaptive
layouts, voice pipeline metrics, MCP tool server. See
[ROADMAP.md](ROADMAP.md) and [docs/product-thesis.md](docs/product-thesis.md).

## Design decisions

- [ADR-0001: Reliability gates launch, model quality informs it](docs/adr/0001-reliability-before-model-quality.md)
- [ADR-0002: Permissions are a product surface](docs/adr/0002-permissions-as-product-surface.md)

## Known limitations

- Public scenarios only. Real device fleets add sensor noise, OEM variance,
  and regulatory constraints this lab simulates in simplified form.
- Synthetic demo data stays labelled as synthetic. Real measurements name
  the hardware, model, and date.
- Voice model quality stays out of scope. Evaluation method, policy, and
  failure modes carry the project.

## How this was built

Designed and directed by Galya Harutyunyan. Implemented with AI coding
tools. Every change lands through a pull request with the reasoning,
alternatives, and test steps written down.

## License

Apache 2.0.
