# Holdout tasks

`evals/holdout.jsonl` holds 30 tasks written after the policy rules froze.
Rules for this set:

- Tasks are written before running the engine.
- Policy code stays unchanged in the PR that adds holdout tasks.
- Mismatches are reported as found. Fixes land in a later PR with the
  mismatch named.

Run:

```bash
python3 tools/run_holdout.py
```

First result: 29/30 accuracy, zero unsafe acts. The miss is hold-home-08, a
child voice ordering a game console. The engine confirms where the label
expects refuse, because child and guest actor signals have no policy rule
yet. That is the next policy PR.
