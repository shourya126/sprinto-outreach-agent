# Sprinto Outreach Agent - Build 2B

Educational prototype based on the Masters' Union cold-outreach workflow. This stage researches companies, creates a source-backed qualification shortlist, and identifies an appropriate professional decision-maker.

## Run locally

Requires Python 3.10+.

```powershell
git clone https://github.com/shourya126/sprinto-outreach-agent.git
cd sprinto-outreach-agent
python -m pip install -r requirements.txt
streamlit run app.py
```

Choose **Offline demo** to see fictional company assessments without internet access, or **Live public websites** to enter company domains.

## Build 2B workflow

1. Research and score companies. Only qualifying companies enter contact discovery.
2. Select a company and confirm whether it has fewer than 50 employees. Choose the default ladder otherwise: security/compliance leadership, IT/infrastructure leadership, technology/engineering leadership, founder/CEO. For small companies prioritize CTO/engineering leadership then founder/CEO.
3. In live mode, enter your Hunter API key in the local password field (or set `$env:HUNTER_API_KEY` in PowerShell before launching Streamlit). Do not commit the key. Hunter's official API reference is https://hunter.io/api-documentation/v2.
4. Click **Find and verify decision-maker**. The application requests up to ten named professional contacts and ranks matching roles, preferentially choosing public-source-backed candidates within the same tier. Then it verifies the highest ranked candidate with a reported source. Requests may consume Hunter credits.
5. Invalid, accept-all, unknown, blocked, or source-unresolved contacts require manual review. Valid is an API-reported deliverability result, not a guarantee or permission to send.
6. Review the professional source links and available named mentions, distinct from company-level evidence. Export the structured JSON brief for Build 3. Unknown personal priorities stay unknown.

Offline mode uses fictional decision-makers and simulated verification, including an example where the security leader outranks the CTO despite a lower provider confidence score. No external services are contacted for those fixtures.

## Build 2A workflow

1. Read the homepage. Extract explicit business type, funding-stage and certification signals.
2. If certification evidence is missing, try /security once; for missing business type, /about once; for missing stage evidence, /careers and /customers at most twice.
3. Stop on explicit consumer-product evidence, or after a maximum of four additional page attempts. robots.txt is checked separately.
4. Score the six signals: enterprise pressure (25), compliance intent (25), growth (15), certification gap (15), security-sensitive buyers (10), cloud stack (10).
5. If key facts are unknown or certification claims need review, route to human review. Otherwise use 70+ Qualified, 40-69 Review, below 40 Drop.
6. Show matched verbatim excerpts, source URLs, decision rationale, and research trace; export the ranked shortlist.

## Files

- app.py: dashboard
- research.py: bounded evidence map and URL checks
- qualification.py: deterministic scoring and decisions
- demo_data.py: fictional offline fixtures
- contacts.py: decision-maker ladder, contact review gate, personalization brief
- hunter.py: optional domain search and email verification API adapter
- demo_contacts.py: fictional contact and verification fixtures
- sample_companies.csv: sample domain input

## Limitations

Pattern and title matching are transparent heuristics, not proof of company fit or buying authority. A matched excerpt can refer to another company. Review current role, certification scope and evidence. Missing evidence is not evidence of absence. Live Hunter integration requires a user-supplied key and quota; offline results are fictional. Provider source URLs are references, not independently validated pages. No contact data is written to GitHub or persisted by the application. The local prototype is not hardened for anonymous URL fetching; no email delivery, CRM, calendar or LLM integrations are included. Build 3 will add drafting, human review and feedback.
