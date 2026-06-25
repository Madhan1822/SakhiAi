"""Grievance Agent — files & tracks complaints, escalates automatically if unresolved."""

from app.agents.base_agent import AgentResult, BaseAgent
from app.integrations.core_banking_stub import file_grievance


class GrievanceAgent(BaseAgent):
    name = "grievance_agent"

    def handle(self, user_id: str, message: str, context: dict) -> AgentResult:
        description = message.strip()
        if len(description) < 5:
            return AgentResult(
                message="I'm sorry you're facing an issue. Could you briefly describe "
                        "what went wrong so I can file a complaint on your behalf?"
            )

        # Grievances don't move money, so no OTP checkpoint is required —
        # but we still confirm with the user before filing.
        return AgentResult(
            message=(
                f"I'm ready to file this complaint: \"{description}\". "
                "Shall I go ahead and submit it?"
            ),
            requires_checkpoint=True,
            checkpoint_reason="Confirm to file this grievance.",
            data={"description": description},
        )

    def confirm_checkpoint(self, user_id: str, context: dict) -> AgentResult:
        description = context.get("description", "")
        result = file_grievance(user_id, description)
        return AgentResult(
            message=(
                f"Your complaint has been filed. Ticket ID: {result['ticket_id']}. "
                "If it isn't resolved within 7 days, it will be automatically escalated "
                "to a senior branch officer."
            ),
            task_complete=True,
            data=result,
        )
