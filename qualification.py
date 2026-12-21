"""Transparent first-pass ICP signals for the Sprinto outreach prototype."""
from dataclasses import dataclass, asdict

SIGNALS = {
    "enterprise_buyer_pressure": (25, ("enterprise", "security questionnaire", "vendor assessment", "procurement")),
    "active_compliance_intent": (25, ("soc 2", "iso 27001", "compliance", "audit readiness", "gdpr")),
    "growth_momentum": (15, ("we're hiring", "we are hiring", "careers", "open roles", "series a", "series b", "series c")),
    "certification_gap": (15, ("no certification", "preparing for soc", "working towards iso", "audit preparation")),
    "security_sensitive_buyers": (10, ("fintech", "healthcare", "financial services", "customer data", "security")),
    "cloud_native_stack": (10, ("cloud", "saas", "api", "platform")),
}

@dataclass
class Assessment:
    score: int
    status: str
    signals: dict
    evidence_count: int
    note: str

def assess(text: str) -> Assessment:
    haystack = (text or "").lower()
    signals = {}
    for name, (weight, terms) in SIGNALS.items():
        hits = [term for term in terms if term in haystack]
        # Award the signal's points proportionally to the number of distinct terms found,
        # capped at its rubric weight. This is a heuristic for triage only.
        points = min(weight, round(weight * min(1, len(hits) / 2)))
        signals[name] = {"points": points, "max": weight, "evidence": hits}
    score = sum(x["points"] for x in signals.values())
    evidence_count = sum(bool(x["evidence"]) for x in signals.values())
    status = "Qualified" if score >= 70 and evidence_count >= 3 else "Review" if score >= 40 or evidence_count < 3 else "Drop"
    note = "Keyword-based estimate; verify supporting evidence before outreach."
    return Assessment(score, status, signals, evidence_count, note)

def assessment_dict(text: str) -> dict:
    return asdict(assess(text))
