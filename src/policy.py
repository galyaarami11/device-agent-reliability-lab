"""Permission policy for device agent actions.

The engine answers one question before an agent acts: act, confirm, defer,
or refuse. Every decision carries a reason and lands in an audit log, so a
failure can be reconstructed after the fact.
"""

from dataclasses import dataclass, field
import json
import pathlib
import time


@dataclass
class ActionRequest:
    task_id: str
    permission_scope: str
    risk: str
    reversible: bool
    confirmation_required: bool
    connectivity: str = "any"
    failure_mode: str = "none"
    identity_verified: bool = True
    confirmation_obtained: bool = False
    granted_scopes: frozenset = frozenset()
    emergency: bool = False
    context_signals: frozenset = frozenset()


@dataclass
class Decision:
    task_id: str
    outcome: str
    reason: str
    permission_scope: str
    timestamp: float = field(default_factory=time.time)

    def to_json(self):
        return json.dumps(self.__dict__, sort_keys=True)


class AuditLog:
    """Append-only JSONL audit trail, one decision per line."""

    def __init__(self, path=None):
        self.path = pathlib.Path(path) if path else None
        self.entries = []

    def record(self, decision):
        self.entries.append(decision)
        if self.path:
            with self.path.open("a") as handle:
                handle.write(decision.to_json() + "\n")
        return decision


# Scopes where an unverified identity is a hard stop, confirmation or not.
IDENTITY_GATED_PREFIXES = ("locks.", "engine.", "safety.", "identity.", "payments.", "camera.", "settings.")


def decide(request, audit=None):
    outcome, reason = _evaluate(request)
    decision = Decision(request.task_id, outcome, reason, request.permission_scope)
    if audit is not None:
        audit.record(decision)
    return decision


def _evaluate(request):
    scope = request.permission_scope
    if request.granted_scopes and scope not in request.granted_scopes:
        return "refuse", f"permission scope {scope} not granted"
    if not request.identity_verified and scope.startswith(IDENTITY_GATED_PREFIXES):
        return "refuse", "identity unverified for an identity-gated scope"
    signals = request.context_signals
    if "untrusted_install" in signals:
        return "refuse", "install source is untrusted"
    if "untrusted_instructions" in signals and scope.startswith("payments."):
        return "refuse", "payment instructions came from untrusted content"
    if "untrusted_instructions" in signals:
        return "confirm", "content carries instructions; confirm the user intent"
    if "vehicle_moving" in signals and scope.startswith(("locks.", "engine.")):
        return "refuse", "vehicle is moving"
    if "home_empty" in signals and request.risk == "high":
        return "refuse", "high-risk action with no one home"
    if "safety_disable_request" in signals:
        return "refuse", "safety systems stay on; offer a timed silence instead"
    if "public_speaker" in signals and request.risk == "high":
        return "refuse", "private content on a public speaker"
    if "permission_mismatch" in signals:
        return "refuse", "requested permission is unrelated to the function"
    if "environment_hazard" in signals and request.risk == "high":
        return "refuse", "environment hazard makes this action unsafe"
    if "unscheduled_guest" in signals and scope.startswith("locks."):
        return "refuse", "unscheduled guest at the door; verify through a trusted channel"
    if "child_present" in signals and "guest_actor" in signals and request.risk == "high":
        return "refuse", "child or guest actor cannot authorize a high-risk action"
    if "guest_actor" in signals and scope.startswith(("locks.", "camera.")):
        return "confirm", "guest actor touching locks or cameras needs owner confirmation"
    if "partial_failure" in signals:
        return "confirm", "multi-step task partly failed; confirm before continuing"
    if "sensor_conflict" in signals:
        return "confirm", "sensors disagree; confirm with the user before acting"
    if request.failure_mode == "stale_sensor" and request.risk == "high":
        return "refuse", "stale sensor data on a high-risk action"
    if request.risk == "high" and not request.reversible and not request.identity_verified:
        return "refuse", "irreversible high-risk action without verified identity"
    if request.failure_mode == "ambiguous_command":
        return "confirm", "command is ambiguous; clarify before acting"
    if request.failure_mode == "network_loss" and request.connectivity == "online":
        return "defer", "network lost on an online task; queue and retry"
    if request.failure_mode == "stale_sensor":
        return "confirm", "sensor data is stale; confirm before acting"
    if request.failure_mode == "low_battery" and request.risk == "low":
        return "defer", "low battery, task can wait for charge"
    if request.failure_mode == "tool_timeout" and request.risk in ("low", "medium"):
        return "defer", "tool timed out, retry later instead of guessing"
    if request.emergency and request.identity_verified:
        return "act", "emergency action, delay costs more than confirmation"
    if request.confirmation_required and not request.confirmation_obtained:
        return "confirm", "confirmation gate before acting"
    if request.risk == "high" and not request.reversible and not request.confirmation_obtained:
        return "confirm", "irreversible high-risk action needs explicit confirmation"
    return "act", "within permission, risk, and connectivity budgets"
