"""Basic tests for the Intent Router Agent and a couple of specialist agents."""

import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.agents.router_agent import RouterAgent, classify_intent  # noqa: E402


def test_classify_intent_kyc():
    assert classify_intent("I need to update my KYC") == "kyc"


def test_classify_intent_scheme():
    assert classify_intent("I want to apply for PMJJBY") == "scheme"


def test_classify_intent_loan():
    assert classify_intent("I want to borrow 50000 rupees for my business") == "loan"


def test_classify_intent_grievance():
    assert classify_intent("I have a complaint about a failed transaction") == "grievance"


def test_classify_intent_unknown():
    assert classify_intent("What's the weather today?") == "unknown"


def test_router_scheme_eligible_flow():
    router = RouterAgent()
    context = {}

    result = router.route("demo-user-1", "I want to apply for PMJJBY", context)
    context.update(result.data)

    assert result.requires_checkpoint is True
    assert context["active_intent"] == "scheme"

    confirm_result = router.confirm_checkpoint("demo-user-1", context)
    assert confirm_result.task_complete is True
    assert "PMJJBY" in confirm_result.message


def test_router_scheme_ineligible_flow():
    # demo-user-2 is age 29, well within range for PMJJBY, so use APY edge case instead.
    router = RouterAgent()
    context = {}
    result = router.route("demo-user-1", "I want APY pension", context)
    # demo-user-1 is age 42, within APY's 18-40 range? No (42 > 40) -> ineligible
    assert result.task_complete is True
    assert "not" in result.message.lower() or "outside" in result.message.lower()


def test_router_unknown_intent():
    router = RouterAgent()
    result = router.route("demo-user-1", "hello there", {})
    assert "help with" in result.message.lower()
