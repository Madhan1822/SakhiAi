"""
WhatsApp Business API webhook stub.

This shows the shape of a real WhatsApp integration without including any
real credentials or making live API calls. Wire this up to the actual
WhatsApp Business API (e.g. via Meta's Cloud API or a provider like Twilio)
once you have approved business credentials.
"""

from typing import Any


def parse_incoming_whatsapp_payload(payload: dict) -> dict:
    """
    Normalize a WhatsApp webhook payload into the common shape used by the
    router: {"user_id": ..., "message": ...}.

    Real WhatsApp webhook payloads are nested under
    entry -> changes -> value -> messages. Adjust this parser to match
    whichever provider (Meta Cloud API, Twilio, Gupshup, etc.) you use.
    """
    try:
        entry = payload["entry"][0]
        change = entry["changes"][0]["value"]
        message = change["messages"][0]
        return {
            "user_id": message["from"],
            "message": message.get("text", {}).get("body", ""),
        }
    except (KeyError, IndexError):
        return {"user_id": None, "message": None}


def build_outgoing_whatsapp_payload(to_user_id: str, text: str) -> dict[str, Any]:
    """Build the payload shape expected by the WhatsApp Business API send-message endpoint."""
    return {
        "messaging_product": "whatsapp",
        "to": to_user_id,
        "type": "text",
        "text": {"body": text},
    }
