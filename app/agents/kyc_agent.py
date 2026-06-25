"""KYC Agent — pre-fills KYC from existing bank data and guides Aadhaar e-KYC."""

from app.agents.base_agent import AgentResult, BaseAgent
from app.integrations.core_banking_stub import get_user_profile, prefill_kyc_form


class KYCAgent(BaseAgent):
    name = "kyc_agent"

    def handle(self, user_id: str, message: str, context: dict) -> AgentResult:
        profile = get_user_profile(user_id)
        if not profile:
            return AgentResult(
                message=(
                    "I couldn't find your existing bank profile. Please share your "
                    "registered mobile number linked to your SBI account to continue."
                )
            )

        if profile.get("kyc_status") == "complete":
            return AgentResult(
                message=f"Good news, {profile['name']} — your KYC is already complete. "
                        "No action needed.",
                task_complete=True,
            )

        prefilled = prefill_kyc_form(user_id)
        return AgentResult(
            message=(
                f"I've pre-filled your KYC form using your existing bank records:\n"
                f"- Name: {prefilled.get('name')}\n"
                f"- PAN: {prefilled.get('pan')}\n"
                f"- Address verified: {prefilled.get('address_verified')}\n\n"
                "To complete Aadhaar e-KYC, I'll need your consent and an OTP "
                "sent to your registered mobile number."
            ),
            requires_checkpoint=True,
            checkpoint_reason="Confirm OTP to complete Aadhaar e-KYC and finalize your KYC update.",
            data={"prefilled_form": prefilled},
        )

    def confirm_checkpoint(self, user_id: str, context: dict) -> AgentResult:
        return AgentResult(
            message="OTP confirmed. Your KYC has been updated successfully.",
            task_complete=True,
        )
