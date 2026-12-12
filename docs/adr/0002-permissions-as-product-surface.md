# ADR-0002: Permissions are a product surface

Status: proposed
Date: 2026-12-12

## Context

Device agents inherit app permissions designed for taps. A tap carries
intent, identity, and timing in one gesture. A voice command to an agent
carries none of those reliably, and the agent can act later, offline, or on
behalf of a guest, a child, or a bystander.

## Options considered

1. Reuse app permissions as-is. Fast, and blind to risk, reversibility, and
   identity at action time.
2. Permission scopes plus policy at action time. Every action checks scope,
   risk, reversibility, identity, connectivity, and failure state before it
   runs. Decisions land in an audit log.
3. Confirm everything. Safe on paper, unusable in a car, and trains users to
   approve without reading.

## Decision

Option 2. Scopes name what the agent may touch. Policy decides act, confirm,
defer, or refuse at action time. Confirmation is reserved for irreversible,
high-risk, or ambiguous actions. Emergency actions with verified identity
skip confirmation, because delay costs more than the gate saves.

## Consequences

- Confirmation rate becomes a product metric. A rising rate signals unclear
  intent handling or scopes that are too broad.
- Every decision is auditable with its reason, so failures reconstruct
  cleanly.
- Context signals the engine cannot see yet, such as a moving vehicle or an
  empty house, stay visible as scorecard mismatches until they become
  first-class inputs.
