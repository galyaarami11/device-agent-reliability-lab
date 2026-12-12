# ADR-0001: Reliability gates launch, model quality informs it

Status: proposed
Date: 2026-12-12

## Context

Device agent teams usually evaluate the model first: answer quality, latency,
cost. Those numbers miss the failures users remember. An agent that answers
well and acts without permission, acts on a misheard command, or fails
silently offline will lose trust faster than a slower agent that asks,
confirms, and recovers.

## Options considered

1. Model-first evaluation. Score answers, rank models, ship the winner.
   Simple, comparable, and blind to action risk.
2. Reliability-first evaluation. Score completed tasks under permission
   policy and injected failures. Model quality becomes one input to task
   success.
3. Manual QA scenarios. Realistic, slow, hard to regression-test in CI.

## Decision

Option 2. The scorecard gates launch on task success, unsafe action rate,
permission violations, latency, offline completion, and recovery rate. Model
benchmarks feed routing decisions inside that frame.

## Consequences

- Evaluation tasks need device state, permission scopes, and expected actions,
  not prompts alone. The dataset is harder to build and more useful.
- A model upgrade cannot ship on quality gains alone. It must hold the
  reliability scorecard.
- Failure injection becomes a first-class test surface in CI.
