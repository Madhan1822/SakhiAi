"""
Intent Router Agent — classifies an incoming message into a task domain and
dispatches to the matching specialist agent.

In this prototype, routing uses simple keyword matching so the architecture is
easy to read and test. Swap `classify_intent` for an LLM-based classifier
(e.g. a small prompt to a fine-tuned model) for production use — the rest of
the orchestration logic does not need to change.
"""

from app.agents.base_agent import AgentResult
from app.agents.grievance_agent import GrievanceAgent
from app.agents.kyc_agent import KYCAgent
from app.agents.loan_agent import LoanAgent
from app.agents.scheme_agent import SchemeAgent

_INTENT_KEYWORDS = {
    "kyc": ["kyc", "know your customer", "update my details", "aadhaar update"],
    "scheme": ["pmjjby", "pmsby", "apy", "scheme", "insurance", "pension", "jeevan jyoti",
               "suraksha bima", "atal pension"],
    "loan": ["loan", "borrow", "credit", "emi"],
    "grievance": ["complaint", "grievance", "issue", "problem", "not working", "fraud"],
}

_AGENT_REGISTRY = {
    "kyc": KYCAgent(),
    "scheme": SchemeAgent(),
    "loan": LoanAgent(),
    "grievance": GrievanceAgent(),
}


def classify_intent(message: str) -> str:
    """Return one of: kyc, scheme, loan, grievance, unknown."""
    lowered = message.lower()
    for intent, keywords in _INTENT_KEYWORDS.items():
        if any(keyword in lowered for keyword in keywords):
            return intent
    return "unknown"


class RouterAgent:
    """Top-level orchestrator. Not a BaseAgent itself — it dispatches to one."""

    name = "router_agent"

    def route(self, user_id: str, message: str, context: dict) -> AgentResult:
        intent = context.get("active_intent") or classify_intent(message)

        agent = _AGENT_REGISTRY.get(intent)
        if not agent:
            return AgentResult(
                message=(
                    "I can help with KYC updates, government scheme enrollment "
                    "(PMJJBY/PMSBY/APY), loan applications, or filing a complaint. "
                    "Which of these would you like help with?"
                )
            )

        result = agent.handle(user_id, message, context)
        # Remember which agent/intent is active so multi-turn conversations
        # (e.g. "yes I confirm") route back to the same agent.
        result.data.setdefault("active_intent", intent)
        return result

    def confirm_checkpoint(self, user_id: str, context: dict) -> AgentResult:
        intent = context.get("active_intent")
        agent = _AGENT_REGISTRY.get(intent)
        if not agent:
            return AgentResult(message="There's nothing pending confirmation right now.")
        return agent.confirm_checkpoint(user_id, context)
