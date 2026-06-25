"""Loan-Application Agent — walks first-time borrowers through documentation & submission."""

import re
from typing import Optional

from app.agents.base_agent import AgentResult, BaseAgent
from app.integrations.core_banking_stub import submit_loan_application

_AMOUNT_PATTERN = re.compile(r"(\d[\d,]*)\s*(rs|rupees|inr)?", re.IGNORECASE)


def _extract_amount(message: str) -> Optional[float]:
    match = _AMOUNT_PATTERN.search(message.replace(",", ""))
    if match:
        try:
            return float(match.group(1))
        except ValueError:
            return None
    return None


class LoanAgent(BaseAgent):
    name = "loan_agent"

    def handle(self, user_id: str, message: str, context: dict) -> AgentResult:
        amount = _extract_amount(message) or context.get("amount")
        purpose = context.get("purpose")

        if not amount:
            return AgentResult(
                message="How much would you like to borrow, and for what purpose "
                        "(e.g. crop input, small business, home repair)?"
            )

        if not purpose:
            # naive purpose extraction — in production this would be a proper NLU step
            for keyword in ["crop", "business", "home", "education", "medical"]:
                if keyword in message.lower():
                    purpose = keyword
                    break
            purpose = purpose or "general purpose"

        return AgentResult(
            message=(
                f"I can help you apply for a loan of ₹{amount:,.0f} for {purpose}. "
                "I'll pre-fill your application with your existing KYC details. "
                "Please confirm via OTP to submit."
            ),
            requires_checkpoint=True,
            checkpoint_reason=f"Confirm OTP to submit your loan application for ₹{amount:,.0f}.",
            data={"amount": amount, "purpose": purpose},
        )

    def confirm_checkpoint(self, user_id: str, context: dict) -> AgentResult:
        amount = context.get("amount", 0)
        purpose = context.get("purpose", "general purpose")
        result = submit_loan_application(user_id, amount, purpose)
        return AgentResult(
            message=(
                f"Your loan application has been submitted. "
                f"Reference ID: {result['reference_id']}. "
                "A branch officer will review and contact you within 3 working days."
            ),
            task_complete=True,
            data=result,
        )
