# Device Agent Reliability Lab: product thesis

AI agents on real devices fail in ways chatbots do not. A wrong answer in chat
costs trust. A wrong action in a car, home, or wearable can unlock a door,
send a message, drain a battery, or distract a driver. Model quality is one
input. Reliability is the product.

This project builds the reliability layer device agents need before they ship:
evaluation tasks, permission policy, failure injection, latency budgets,
offline fallback, audit logs, and scorecards a product team can gate a launch
on.

## Who it serves

- Product teams shipping voice and agent features on phones, vehicles,
  wearables, and home devices.
- Platform teams setting permission scopes and confirmation gates for agent
  actions.
- Quality teams measuring task success, unsafe actions, and recovery after
  failure.

## What good looks like

Every agent action answers five questions before it runs:

1. Is the user intent clear enough to act?
2. Does the agent hold permission for this action on this device?
3. Is the action reversible? Irreversible actions need confirmation.
4. Can the device complete it within latency, battery, and connectivity
   budgets, including offline?
5. Is the decision logged well enough to audit after a failure?

## Metrics that gate launch

- Task success rate by scenario and device class.
- Unsafe action rate. Target zero for irreversible actions without
  confirmation.
- Permission violation rate. Target zero.
- Latency p50 and p95 from intent to completed action.
- Offline completion rate for tasks classified as on-device.
- Recovery rate after injected failures: network loss, stale sensor data,
  ambiguous voice command, tool timeout, low battery.
- Cost per successful task across local, hybrid, and cloud routing.

## Relationship to the on-device LLM benchmark

The companion benchmark, `on_device_llm_benchmark`, measures when a local model is good
enough to replace a cloud model: latency, quality, and cost per task, with a
routing decision per task. The reliability lab extends that work from model
routing to agent actions. Routing decides where inference runs. Policy
decides whether the agent may act at all.

## Scope guardrails

- Public scenarios and public APIs only.
- No employer code, codenames, partner details, or internal terminology.
- Synthetic demo data stays labelled as synthetic. Real measurements name the
  hardware, model, and date.
- Voice model quality stays out of scope. Evaluation method, policy, and
  failure modes carry the project.

## How this was built

Designed and directed by Galya Harutyunyan. Implemented with AI coding tools.
Every change lands through a pull request with the reasoning, alternatives,
and test steps written down.
