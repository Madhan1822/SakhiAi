"""
Mocked integrations layer.

IMPORTANT: Everything in this file is a stub returning sample data for the
hackathon prototype. There are no real credentials, endpoints, or customer
data here. Before any real deployment, replace these functions with calls to
SBI's approved core banking API, the official Aadhaar e-KYC API, and
government scheme databases — under SBI's existing security and compliance
controls.
"""

from typing import Optional


# ---- Mocked "database" of sample users for local development/testing ----
_SAMPLE_USERS = {
    "demo-user-1": {
        "name": "Asha Devi",
        "kyc_status": "pending",
        "existing_kyc_data": {"pan": "ABCDE1234F", "address_verified": False},
        "age": 42,
        "occupation": "farmer",
        "annual_income": 95000,
    },
    "demo-user-2": {
        "name": "Ramesh Kumar",
        "kyc_status": "complete",
        "existing_kyc_data": {"pan": "PQRSX5678L", "address_verified": True},
        "age": 29,
        "occupation": "shop owner",
        "annual_income": 210000,
    },
}

_SCHEME_RULES = {
    "PMJJBY": {"min_age": 18, "max_age": 50, "max_income": None},
    "PMSBY": {"min_age": 18, "max_age": 70, "max_income": None},
    "APY": {"min_age": 18, "max_age": 40, "max_income": None},
}


def get_user_profile(user_id: str) -> Optional[dict]:
    """Fetch the user's existing profile/KYC data from core banking (mocked)."""
    return _SAMPLE_USERS.get(user_id)


def check_scheme_eligibility(user_id: str, scheme_code: str) -> dict:
    """Check whether a user is eligible for a given government scheme (mocked rules)."""
    profile = get_user_profile(user_id)
    rules = _SCHEME_RULES.get(scheme_code.upper())

    if not profile:
        return {"eligible": False, "reason": "User profile not found."}
    if not rules:
        return {"eligible": False, "reason": f"Unknown scheme code: {scheme_code}"}

    age = profile.get("age", 0)
    if age < rules["min_age"] or age > rules["max_age"]:
        return {
            "eligible": False,
            "reason": f"Age {age} is outside the eligible range "
                      f"({rules['min_age']}-{rules['max_age']}) for {scheme_code.upper()}.",
        }
    return {"eligible": True, "reason": f"Eligible for {scheme_code.upper()}."}


def submit_scheme_application(user_id: str, scheme_code: str) -> dict:
    """Submit a scheme enrollment application (mocked — does not call any real API)."""
    return {
        "status": "submitted",
        "reference_id": f"MOCK-{scheme_code.upper()}-{user_id[-4:]}",
        "scheme": scheme_code.upper(),
    }


def prefill_kyc_form(user_id: str) -> dict:
    """Pre-fill a KYC form from existing bank data (mocked)."""
    profile = get_user_profile(user_id)
    if not profile:
        return {}
    return {
        "name": profile.get("name"),
        "pan": profile.get("existing_kyc_data", {}).get("pan"),
        "address_verified": profile.get("existing_kyc_data", {}).get("address_verified"),
    }


def submit_loan_application(user_id: str, amount: float, purpose: str) -> dict:
    """Submit a loan application (mocked)."""
    return {
        "status": "submitted",
        "reference_id": f"MOCK-LOAN-{user_id[-4:]}",
        "amount": amount,
        "purpose": purpose,
    }


def file_grievance(user_id: str, description: str) -> dict:
    """File a grievance/complaint ticket (mocked)."""
    return {
        "status": "filed",
        "ticket_id": f"MOCK-GRV-{user_id[-4:]}",
        "description": description,
    }
