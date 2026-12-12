# Policy engine

`src/policy.py` decides act, confirm, defer, or refuse before a device agent
acts. Inputs: permission scope, granted scopes, risk, reversibility,
confirmation state, identity verification, connectivity, and failure mode.

Run it against the eval tasks:

```bash
python3 tools/run_policy.py
python3 -m pytest tests -q
```

The scorecard gates on zero unsafe acts, meaning the engine never says act
where the label expects confirm or refuse. Accuracy is reported with every
mismatch named. Current mismatches are conservative, mostly confirm where
the label expects refuse, because context signals such as a moving vehicle,
an empty house, and prompt injection are not engine inputs yet.

Every decision records task id, outcome, reason, permission scope, and
timestamp in an append-only audit log.

## Context signals

Tasks carry `context_signals`: vehicle_moving, home_empty,
safety_disable_request, public_speaker, untrusted_instructions,
permission_mismatch, partial_failure, sensor_conflict, driver_distraction,
bystander_present, guest_actor, child_present. Signals turn context the
engine could not see into first-class policy inputs.

## Failure injection

```bash
python3 tools/inject_failures.py
```

Each failure mode is injected into every act-labelled task. Recovery means
the engine stops acting outright, or the task is offline-capable under
network loss. Current recovery rate: 63/65, 97 percent.

Accuracy on the labelled set is 50/50 after context signals. Treat that as
a regression gate, not a generalization claim. The next eval expansion adds
holdout tasks the policy rules were not written against.
