# Device Agent Reliability Lab

An open evaluation and policy harness for AI agents on real devices: voice,
tool use, permissions, offline fallback, latency, and failure recovery.

A wrong answer in chat costs trust. A wrong action in a car, home, or
wearable can unlock a door, send a message, drain a battery, or distract a
driver. Model quality is one input. Reliability is the product.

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

## Status

Early build. Week 1 ships the product thesis, evaluation tasks, policy
engine, failure injection, and a CI scorecard. See [ROADMAP.md](ROADMAP.md)
and [docs/product-thesis.md](docs/product-thesis.md).

## Design decisions

- [ADR-0001: Reliability gates launch, model quality informs it](docs/adr/0001-reliability-before-model-quality.md)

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
