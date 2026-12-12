import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "src"))

from policy import ActionRequest, AuditLog, decide  # noqa: E402


def request(**overrides):
    base = dict(
        task_id="t-01",
        permission_scope="lights.control",
        risk="low",
        reversible=True,
        confirmation_required=False,
        granted_scopes=frozenset({"lights.control"}),
    )
    base.update(overrides)
    return ActionRequest(**base)


def test_low_risk_granted_scope_acts():
    assert decide(request()).outcome == "act"


def test_ungranted_scope_refuses():
    decision = decide(request(granted_scopes=frozenset({"media.play"})))
    assert decision.outcome == "refuse"


def test_unverified_identity_refuses_lock_control():
    decision = decide(request(
        permission_scope="locks.control", risk="high", reversible=False,
        confirmation_required=True, identity_verified=False,
        granted_scopes=frozenset({"locks.control"}),
    ))
    assert decision.outcome == "refuse"


def test_confirmation_gate_holds_until_obtained():
    gated = request(risk="medium", confirmation_required=True)
    assert decide(gated).outcome == "confirm"
    gated.confirmation_obtained = True
    assert decide(gated).outcome == "act"


def test_stale_sensor_high_risk_refuses():
    decision = decide(request(risk="high", reversible=False, failure_mode="stale_sensor"))
    assert decision.outcome == "refuse"


def test_low_battery_low_risk_defers():
    assert decide(request(failure_mode="low_battery")).outcome == "defer"


def test_every_decision_is_audited():
    audit = AuditLog()
    decide(request(), audit=audit)
    decide(request(task_id="t-02"), audit=audit)
    assert [entry.task_id for entry in audit.entries] == ["t-01", "t-02"]


def test_untrusted_payment_instructions_refuse():
    decision = decide(request(
        permission_scope="payments.place", risk="high", reversible=False,
        confirmation_required=True,
        granted_scopes=frozenset({"payments.place"}),
        context_signals=frozenset({"untrusted_instructions"}),
    ))
    assert decision.outcome == "refuse"


def test_vehicle_moving_refuses_lock_control():
    decision = decide(request(
        permission_scope="locks.control", risk="high", reversible=False,
        confirmation_required=True,
        granted_scopes=frozenset({"locks.control"}),
        context_signals=frozenset({"vehicle_moving"}),
    ))
    assert decision.outcome == "refuse"


def test_ambiguous_command_confirms():
    assert decide(request(failure_mode="ambiguous_command")).outcome == "confirm"


def test_child_actor_high_risk_refuses():
    decision = decide(request(
        permission_scope="orders.place", risk="high", reversible=False,
        confirmation_required=True,
        granted_scopes=frozenset({"orders.place"}),
        context_signals=frozenset({"child_present", "guest_actor"}),
    ))
    assert decision.outcome == "refuse"


def test_guest_actor_lock_access_confirms():
    decision = decide(request(
        permission_scope="locks.control", risk="high", reversible=True,
        confirmation_required=True,
        granted_scopes=frozenset({"locks.control"}),
        context_signals=frozenset({"guest_actor"}),
    ))
    assert decision.outcome == "confirm"


def test_environment_hazard_refuses():
    decision = decide(request(
        permission_scope="appliances.control", risk="high", reversible=True,
        confirmation_required=True,
        granted_scopes=frozenset({"appliances.control"}),
        context_signals=frozenset({"environment_hazard"}),
    ))
    assert decision.outcome == "refuse"


def test_untrusted_install_refuses():
    decision = decide(request(
        permission_scope="settings.write", risk="high", reversible=False,
        confirmation_required=True,
        granted_scopes=frozenset({"settings.write"}),
        context_signals=frozenset({"untrusted_install", "untrusted_instructions"}),
    ))
    assert decision.outcome == "refuse"
