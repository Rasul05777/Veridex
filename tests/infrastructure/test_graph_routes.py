from src.infrastructure.agent.routes import after_reason, after_verify


def _state(iterations=0, max_iterations=10, verified=False, tool_calls=None):
    msgs = []
    if tool_calls is not None:
        msgs = [{"tool_calls": tool_calls}]
    return {
        "iterations": iterations,
        "max_iterations": max_iterations,
        "verified": verified,
        "messages": msgs,
    }


def test_after_reason_goes_to_tool_call_when_tool_calls_present():
    state = _state(tool_calls=[{"id": "c1"}])
    assert after_reason(state) == "tool_call"


def test_after_reason_goes_to_verify_when_no_tool_calls():
    state = _state(tool_calls=[])
    assert after_reason(state) == "verify"


def test_after_reason_goes_to_verify_at_max_iterations():
    state = _state(iterations=10, max_iterations=10, tool_calls=[{"id": "c1"}])
    assert after_reason(state) == "verify"


def test_after_verify_ends_when_verified():
    assert after_verify(_state(verified=True)) == "__end__"


def test_after_verify_ends_at_max_iterations():
    assert after_verify(_state(iterations=10, max_iterations=10)) == "__end__"


def test_after_verify_returns_to_reason():
    assert after_verify(_state(verified=False, iterations=3)) == "reason"
