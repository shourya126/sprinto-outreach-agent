"""Build 2B: deterministic contact selection, verification and research brief."""
import re

LADDER = [
    (1, "Security or compliance leadership", r"\bciso\b|chief information security officer|(?:head|director|vp|vice president) of (?:information )?security|(?:head|director|vp|vice president) of compliance"),
    (2, "IT or infrastructure leadership", r"(?:head|director|vp|vice president) of (?:it\b|information technology|infrastructure)|it director|infrastructure director"),
    (3, "Technology or engineering leadership", r"\bcto\b|chief technology officer|(?:head|director|vp|vice president) of engineering|vp engineering"),
    (4, "Founder or CEO", r"\b(?:co[- ]?founder|founder|ceo)\b|chief executive officer"),
]
SMALL_LADDER = {3: 1, 4: 2}

def role_rank(position, small_company=False):
    title = (position or "").lower()
    if re.search(r"\b(?:former|ex[- ]|assistant|intern|junior|student)\b", title):
        return None
    matches = [(t, label) for t, label, pattern in LADDER if re.search(pattern, title)]
    if small_company:
        matches = [(SMALL_LADDER[t], label) for t, label in matches if t in SMALL_LADDER]
    return min(matches, default=None)

def public_sources(raw):
    sources = []
    for source in raw or []:
        if not isinstance(source, dict) or source.get("still_on_page") is False:
            continue
        uri = source.get("uri") or source.get("url")
        if isinstance(uri, str) and uri.startswith(("https://", "http://")):
            sources.append({"url": uri, "last_seen": source.get("last_seen_on") or "unknown"})
    return sources[:5]

def rank_candidates(rows, domain, small_company=False):
    candidates = []
    for row in rows:
        name = " ".join(str(row.get(k) or "").strip() for k in ("first_name", "last_name")).strip()
        role = row.get("position") or row.get("position_raw") or ""
        email = str(row.get("value") or "").strip().lower()
        rank = role_rank(role, small_company)
        if not name or not rank or row.get("type") != "personal":
            continue
        if not re.fullmatch(r"[^@\s]+@[^@\s]+", email):
            continue
        email_domain = email.rsplit("@", 1)[1]
        if email_domain != domain and not email_domain.endswith("." + domain):
            continue
        sources = public_sources(row.get("sources"))
        try:
            confidence = max(0, min(100, int(row.get("confidence") or 0)))
        except (TypeError, ValueError):
            confidence = 0
        candidates.append({"name": name, "role": str(role), "email": email,
                           "tier": rank[0], "reason": rank[1], "confidence": confidence,
                           "sources": sources, "source_status": "Public source reported" if sources else "Source unresolved"})
    # Rank the role before confidence. Prefer source-backed contacts within the same tier.
    ordered = sorted(candidates, key=lambda x: (x["tier"], not bool(x["sources"]), -x["confidence"], x["email"]))
    unique = {}
    for item in ordered:
        unique.setdefault(item["email"], item)
    return list(unique.values())

def finalize_contact(candidate, verification, site, assessment, demo=False):
    status = str(verification.get("status") or "unknown").lower()
    if verification.get("accept_all") or status in ("accept_all", "accept-all"):
        status = "accept_all"
    elif verification.get("disposable") or verification.get("webmail"):
        status = "invalid"
    ready = (status == "valid" and bool(candidate["sources"])
             and assessment.status == "Qualified" and not verification.get("block"))
    # Keep company signals separate from facts about the individual.
    evidence = []
    for key, signal in assessment.signals.items():
        if signal["evidence"]:
            first = signal["evidence"][0]
            evidence.append({"signal": key, "quote": first["quote"], "source": first["source"]})
    name_pattern = re.compile(r"\b" + re.escape(candidate["name"]) + r"\b", re.I)
    person_mentions = []
    for page in site["pages"]:
        match = name_pattern.search(page["text"])
        if match:
            person_mentions.append({"quote": page["text"][max(0,match.start()-80):match.end()+100], "source": page["url"]})
    return {
        "domain": site["domain"], "contact_name": candidate["name"], "job_title": candidate["role"],
        "work_email": candidate["email"], "priority_tier": candidate["tier"],
        "selection_reason": candidate["reason"], "provider_confidence": candidate["confidence"],
        "verification": status, "status": "Ready for draft review" if ready else "Manual review",
        "contact_sources": candidate["sources"], "professional_mentions": person_mentions,
        "company_signals": evidence,
        "suggested_angle": "Explore audit readiness and evidence collection if relevant; confirm before drafting.",
        "context_note": "Role and work email are provider-reported; company signals do not establish personal priorities.",
        "demo": demo,
    }