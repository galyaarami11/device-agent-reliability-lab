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
