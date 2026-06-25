"""Scheme-Matching Agent — checks eligibility & auto-applies for government schemes."""

import re
from typing import Optional

from app.agents.base_agent import AgentResult, BaseAgent
from app.integrations.core_banking_stub import check_scheme_eligibility, submit_scheme_application

_SCHEME_KEYWORDS = {
    "pmjjby": "PMJJBY",
    "jeevan jyoti": "PMJJBY",
    "pmsby": "PMSBY",
    "suraksha bima": "PMSBY",
    "apy": "APY",
    "atal pension": "APY",
}


def _extract_scheme_code(message: str) -> Optional[str]:
    lowered = message.lower()
    for keyword, code in _SCHEME_KEYWORDS.items():
        if keyword in lowered:
            return code
    return None


class SchemeAgent(BaseAgent):
    name = "scheme_agent"

    def handle(self, user_id: str, message: str, context: dict) -> AgentResult:
        scheme_code = _extract_scheme_code(message) or context.get("scheme_code")

        if not scheme_code:
            return AgentResult(
                message=(
                    "Which scheme would you like to apply for? "
                    "I can help with PMJJBY (life insurance), PMSBY (accident insurance), "
                    "or APY (pension)."
                )
            )

        eligibility = check_scheme_eligibility(user_id, scheme_code)
        if not eligibility["eligible"]:
            return AgentResult(message=eligibility["reason"], task_complete=True)

        return AgentResult(
            message=(
                f"You're eligible for {scheme_code}. I can submit your application now — "
                "I just need your confirmation via OTP to proceed."
            ),
            requires_checkpoint=True,
            checkpoint_reason=f"Confirm OTP to submit your {scheme_code} application.",
            data={"scheme_code": scheme_code},
        )

    def confirm_checkpoint(self, user_id: str, context: dict) -> AgentResult:
        scheme_code = context.get("scheme_code", "the scheme")
        result = submit_scheme_application(user_id, scheme_code)
        return AgentResult(
            message=(
                f"Your {scheme_code} application has been submitted. "
                f"Reference ID: {result['reference_id']}."
            ),
            task_complete=True,
            data=result,
        )
