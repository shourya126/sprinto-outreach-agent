"""Evidence-first ICP qualification using the six lecture signals."""
import re
from dataclasses import dataclass, asdict

SIGNALS = {
    "enterprise_buyer_pressure": (25, r"enterprise customers?|security questionnaires?|vendor assessments?|enterprise procurement"),
    "active_compliance_intent": (25, r"preparing for (?:an? )?(?:audit|soc\s*2|iso\s*27001)|seeking (?:soc\s*2|iso\s*27001)|compliance (?:manager|analyst|lead)|audit readiness"),
    "growth_momentum": (15, r"we(?:'re| are) hiring|open (?:roles|positions)|series [abc]\b|recently raised|expanding our team"),
    "certification_gap": (15, r"not yet (?:soc\s*2|iso\s*27001) certified|working (?:toward|towards|on) (?:soc\s*2|iso\s*27001)|preparing for (?:our first |an? )?(?:soc\s*2|iso\s*27001)"),
    "security_sensitive_buyers": (10, r"financial institutions?|healthcare (?:providers?|organizations?)|banks? and fintechs?|sensitive customer data|regulated industries"),
    "cloud_native_stack": (10, r"cloud.native|cloud.based|software as a service|\bsaas\b|rest api|hosted platform"),
}
FACTS = {
    "b2b_saas": r"b2b (?:saas|software)|(?:software|platform|saas) for (?:businesses|companies|teams|enterprises)|enterprise (?:software|platform)|software as a service for",
    "non_b2b": r"(?:consumer|b2c) (?:shopping|retail|marketplace|app)|(?:online|fashion) retail store",
    "stage": r"\bseries [a-e]\b|\bseed[- ]stage\b|\bpre.seed\b|publicly traded",
    "existing_certification": r"\b(?:we are|we're|our company is|we have achieved|is currently)\s+(?:soc\s*2(?: type ii?)? (?:compliant|certified)|iso\s*27001 certified)|\bour (?:soc\s*2|iso\s*27001) (?:certification|type ii report)\b",
}

@dataclass
class Assessment:
    score: int
    status: str
    signals: dict
    evidence_count: int
    note: str
    facts: dict

def find_evidence(pages, pattern, maximum=3):
    results, seen = [], set()
    for page in pages:
        body = page.get("text", "")
        for match in re.finditer(pattern, body, re.I):
            quote = body[max(0, match.start()-85):min(len(body), match.end()+105)].strip()
            key = (page["url"], match.group().lower())
            if key in seen:
                continue
            seen.add(key)
            results.append({"source": page["url"], "quote": quote, "match": match.group()})
            if len(results) >= maximum:
                return results
    return results

def assess(pages):
    if isinstance(pages, str):
        pages = [{"url": "provided text", "text": pages}] if pages else []
    signals = {}
    for name, (weight, pattern) in SIGNALS.items():
        evidence = find_evidence(pages, pattern)
        signals[name] = {"points": weight if evidence else 0, "max": weight, "evidence": evidence}
    facts = {name: find_evidence(pages, pattern) for name, pattern in FACTS.items()}
    stages = {x["match"].lower() for x in facts["stage"]}
    target_stage = bool(stages & {"series a", "series b", "series c"})
    score = sum(s["points"] for s in signals.values())
    count = sum(bool(s["evidence"]) for s in signals.values())
    if facts["existing_certification"]:
        status, note = "Review", "Existing certification language found. Confirm scope before outreach."
    elif facts["non_b2b"] and not facts["b2b_saas"]:
        status, note = "Drop", "Consumer-focused product evidence; outside target ICP."
    elif stages and not target_stage:
        status, note = "Review", "Stage does not match Series A-C; verify before proceeding."
    elif not facts["b2b_saas"] or not target_stage:
        status, note = "Review", "B2B SaaS or Series A-C evidence remains incomplete."
    elif score >= 70:
        status, note = "Qualified", "Meets screening thresholds; confirm excerpts and certification scope."
    elif score >= 40:
        status, note = "Review", "Moderate evidence; human verification required."
    else:
        status, note = "Drop", "Less than 40 points in observed signals; revisit if new evidence appears."
    return Assessment(score, status, signals, count, note, facts)

def assessment_dict(pages):
    return asdict(assess(pages))