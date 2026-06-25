# SakhiAI Architecture

## 1. Design principle

**Task completion, not Q&A.** Every agent in this system owns a banking task end-to-end —
checking eligibility, pre-filling forms, calling backend APIs — and only stops to ask the
human at a *trust checkpoint* (OTP verification, final consent before submission). This is
what distinguishes SakhiAI from a standard FAQ chatbot.

## 2. Flow

1. **Channel layer** — the user reaches SakhiAI via WhatsApp, voice/IVR, or a lightweight app.
   Each channel adapter normalizes the incoming message into a common `IncomingMessage` shape
   (see `app/channels/`).
2. **Intent Router Agent** (`app/agents/router_agent.py`) — classifies the user's message into
   one of: `kyc`, `scheme`, `loan`, `grievance`, or `unknown`, and dispatches to the matching
   specialist agent.
3. **Specialist agents** (`app/agents/*.py`) — each agent:
   - Holds a narrow, well-defined goal (e.g., "get this user enrolled in PMJJBY").
   - Calls into `app/integrations/` to read/write banking, KYC, or scheme data.
   - Returns a structured `AgentResult` containing the next user-facing message and whether
     a human checkpoint (OTP/consent) is required before proceeding.
4. **Human checkpoint** — for any action that touches money movement, final submission, or
   identity confirmation, the orchestrator pauses and requires explicit OTP/consent from the
   user before the agent's action is committed. This is enforced in `base_agent.py` via the
   `requires_checkpoint` flag — no agent can bypass it.
5. **Integrations layer** (`app/integrations/core_banking_stub.py`) — in this prototype, these
   are mocked functions returning realistic sample data. In a real deployment these would be
   replaced with SBI's approved core banking API, the official Aadhaar e-KYC API, and
   government scheme databases, behind SBI's existing security and compliance controls.
6. **Feedback loop** — completed tasks (and any corrections the user made) are logged and can
   be used to fine-tune intent routing and language understanding over time.

## 3. Why multi-agent instead of one large prompt

- **Separation of concerns** — each agent's logic, prompts, and required data sources stay
  small and auditable instead of one sprawling system prompt trying to do everything.
- **Safer failure modes** — if the Scheme Agent fails, it doesn't affect KYC or Loan flows.
- **Clear human-checkpoint enforcement** — the checkpoint requirement lives in the shared base
  class, so every specialist agent inherits it rather than re-implementing it (and possibly
  getting it wrong).
- **Easier extension** — adding a fifth agent (e.g., a Fixed-Deposit Agent) means writing one
  new file that implements the `BaseAgent` interface, not touching existing agent logic.

## 4. Security notes for reviewers

- No agent in this codebase moves money or finalizes a submission without a human-confirmed
  OTP/consent step.
- The integrations layer is fully mocked in this prototype — there are no real credentials,
  endpoints, or customer data anywhere in this repo.
- Before any pilot with real users, this system would need to go through SBI's standard
  security review, data-handling agreements, and Aadhaar-API empanelment process.
