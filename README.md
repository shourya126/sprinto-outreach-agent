# Sprinto Outreach Agent - Build 1

Build 1 turns a small list of company domains into an evidence-backed ICP shortlist. It fetches public company pages, extracts a few visible signals, assigns transparent scores, and flags cases needing human review.

## Run

Requires Python 3.10+.

```powershell
git clone https://github.com/shourya126/sprinto-outreach-agent.git
cd sprinto-outreach-agent
python -m pip install -r requirements.txt
streamlit run app.py
```

Paste one company domain per line, or use the sample domains in the app. Research is limited to each site's homepage, `/about`, `/careers`, `/security`, and `/trust` pages. A page fetch is capped at 8 seconds and 1 MB. The app does not send email or collect personal contact details.

## Current scoring

The six 100-point signals from the class rubric are visible in `qualification.py`. Because Build 1 uses simple public-page keyword evidence, the score is a screening estimate, not a claim that a company is a confirmed buyer. Results with missing evidence are flagged for review.

## Files

- `app.py` - Streamlit user interface
- `research.py` - bounded public-page fetching and evidence extraction
- `qualification.py` - transparent signal scoring and qualification
- `requirements.txt` - runtime dependencies
- `sample_companies.csv` - demonstration input

## Limitations

This is a local educational prototype. Public-page signals can be incomplete or stale. Respect site terms and robots guidance; the prototype does not bypass access controls. No live integrations, email sending, contact discovery, CRM writes, or LLM calls are included yet.
