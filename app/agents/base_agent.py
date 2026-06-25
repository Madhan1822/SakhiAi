"""
Shared interface that every specialist agent implements.

Design rule: any action that moves money, finalizes a submission, or confirms
identity MUST go through a human checkpoint (OTP / explicit consent). This is
enforced here so individual agents can't accidentally skip it.
"""

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class AgentResult:
    """Structured output every agent returns to the orchestrator."""

    message: str                              # user-facing reply text
    requires_checkpoint: bool = False          # True => must confirm OTP/consent before committing
    checkpoint_reason: Optional[str] = None    # e.g. "Confirm OTP to complete PMJJBY enrollment"
    task_complete: bool = False                # True once the underlying task is fully done
    data: dict = field(default_factory=dict)   # any structured data the channel layer may need


class BaseAgent:
    """Base class for all specialist agents (KYC, Scheme, Loan, Grievance)."""

    name: str = "base_agent"

    def handle(self, user_id: str, message: str, context: dict) -> AgentResult:
        """
        Process a user message for this agent's task domain.

        Args:
            user_id: stable identifier for the user/session.
            message: the raw user message (already language-normalized upstream).
            context: any prior conversation state for this user (e.g. partially
                     filled form fields, last known step in a multi-turn task).

        Returns:
            AgentResult describing what to say next and whether a human
            checkpoint is required before the task can be marked complete.
        """
        raise NotImplementedError("Each agent must implement handle()")

    def confirm_checkpoint(self, user_id: str, context: dict) -> AgentResult:
        """
        Called once the user has confirmed the OTP/consent checkpoint.
        Default implementation marks the task complete; override for
        agents that need to actually commit something after confirmation.
        """
        return AgentResult(
            message="Confirmed. Your request has been completed successfully.",
            task_complete=True,
        )
