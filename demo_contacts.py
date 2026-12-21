"""Synthetic fixtures, never live business contacts."""
DEMO_CONTACTS = {
    "auditpilot.example": [
        {"first_name": "Mira", "last_name": "Demo", "position": "Head of Compliance", "value": "mira@auditpilot.example",
         "type": "personal", "confidence": 92, "sources": [{"uri": "https://auditpilot.example/team", "still_on_page": True}]},
        {"first_name": "Rohan", "last_name": "Demo", "position": "CTO", "value": "rohan@auditpilot.example",
         "type": "personal", "confidence": 98, "sources": [{"uri": "https://auditpilot.example/team", "still_on_page": True}]},
        {"first_name": "Nia", "last_name": "Demo", "position": "Compliance Intern", "value": "nia@auditpilot.example",
         "type": "personal", "confidence": 99, "sources": [{"uri": "https://auditpilot.example/team"}]},
    ]
}
def demo_verify(email):
    return {"status": "valid" if email in ("mira@auditpilot.example", "rohan@auditpilot.example") else "unknown",
            "accept_all": False}