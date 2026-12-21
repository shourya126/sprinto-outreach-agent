# Sprinto Outreach Agent - Build 2A

Educational prototype based on the Masters' Union cold-outreach workflow. This stage researches companies and creates a source-backed qualification shortlist.

## Run locally

Requires Python 3.10+.

```powershell
git clone https://github.com/shourya126/sprinto-outreach-agent.git
cd sprinto-outreach-agent
python -m pip install -r requirements.txt
streamlit run app.py
```

Choose **Offline demo** to see fictional company assessments without internet access, or **Live public websites** to enter company domains.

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
- sample_companies.csv: sample domain input

## Limitations

Pattern matching is a transparent heuristic, not a factual verification or LLM extraction. A matched excerpt can refer to a customer or another company, so review its context. Missing evidence is not evidence of absence. Certification status and funding recency require verification. Sites may block requests or render pages with JavaScript; missing data stays unknown. This local learning prototype does not bypass access controls and is not hardened for deployment as an anonymous URL-fetching service. No contact discovery, email, CRM, calendar, or LLM integrations are included. Build 2B will add the decision-maker ladder and verified business contact workflow.