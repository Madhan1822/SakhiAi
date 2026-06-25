# SakhiAI — Agentic Banking Companion for Last-Mile Digital Adoption

**SBI Hackathon — Theme: Agentic AI & Emerging Tech | Problem Statement: Digital Adoption**

SakhiAI is a multi-agent AI system that helps low digital-literacy users (rural, elderly,
first-time smartphone users) *complete* banking tasks — not just answer questions about them.
Instead of a single chatbot, it routes each request to a specialized agent (KYC, Scheme-Matching,
Loan-Application, Grievance) that autonomously plans and executes the task, pausing for the human
only at trust checkpoints (OTP, final consent).

> 📊 Pitch deck: see `/docs/SakhiAI_Pitch_Deck.pptx` (shared separately)
> 🎙️ Demo script: see `/docs/SakhiAI_Demo_Script.md` (shared separately)

---

## Why agentic, not just conversational

| | Typical chatbot | SakhiAI |
|---|---|---|
| Capability | Answers questions about a scheme | Completes the enrollment autonomously |
| Reach | One channel (app/web) | Voice/IVR + WhatsApp + lite app, vernacular-first |
| User effort | User fills the form alone | Agent pre-fills, user just confirms via OTP |

---

## Architecture

```
User (voice/WhatsApp/IVR)
        │
        ▼
 Intent Router Agent ──► identifies task type
        │
        ▼
┌────────────┬──────────────┬─────────────┬─────────────┐
│ KYC Agent  │ Scheme Agent │ Loan Agent  │ Grievance   │
└────────────┴──────────────┴─────────────┴─────────────┘
        │
        ▼
Core Banking API / Aadhaar eKYC / Scheme DB  (mocked in this repo)
        │
        ▼
Human Checkpoint (OTP / consent)
        │
        ▼
Task completed → feedback loop improves future routing
```

See `docs/architecture.md` for the detailed flow and design rationale.

---

## Repo status

This is an **early-stage hackathon prototype skeleton**. It demonstrates the agent-routing
architecture and request/response contracts with mocked banking/KYC backends — it does **not**
connect to any real core banking system, Aadhaar API, or production credentials. Replace the
`app/integrations/` stubs with real, approved API integrations before any production use.

---

## Getting started

```bash
# 1. Clone and enter the repo
git clone https://github.com/<your-username>/sakhiai.git
cd sakhiai

# 2. Create a virtual environment
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the API locally
uvicorn app.main:app --reload

# 5. Try it
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"user_id": "demo-user-1", "message": "I want to apply for PMJJBY"}'
```

### Run tests

```bash
pip install pytest
pytest
```

---

## Project structure

```
sakhiai/
├── app/
│   ├── main.py                  # FastAPI entry point, /chat endpoint
│   ├── agents/
│   │   ├── base_agent.py        # Shared agent interface
│   │   ├── router_agent.py      # Intent Router Agent
│   │   ├── kyc_agent.py         # KYC Agent
│   │   ├── scheme_agent.py      # Scheme-Matching Agent
│   │   ├── loan_agent.py        # Loan-Application Agent
│   │   └── grievance_agent.py   # Grievance Agent
│   ├── channels/
│   │   └── whatsapp_stub.py     # WhatsApp Business API webhook stub
│   └── integrations/
│       └── core_banking_stub.py # Mocked core banking / Aadhaar eKYC / scheme DB
├── docs/
│   └── architecture.md
├── tests/
│   └── test_router_agent.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Roadmap

- **Phase 1:** KYC + Scheme agents, WhatsApp channel, Hindi + 1 regional language
- **Phase 2:** Voice/IVR channel, Loan & Grievance agents, 3 more languages
- **Phase 3:** Pilot with 2–3 SBI branches in a semi-urban district
- **Phase 4:** Scale regionally, integrate with core banking & YONO

## License

MIT — see `LICENSE`. Replace before any production deployment involving real customer data,
which will require SBI's own security, compliance, and data-handling agreements.
