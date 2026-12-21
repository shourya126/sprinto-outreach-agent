import pandas as pd
import streamlit as st
from qualification import assess
from research import normalize_domain, fetch_site

st.set_page_config(page_title="Sprinto Outreach | Build 1", page_icon="??", layout="wide")
st.title("Sprinto Outreach - Company Qualification")
st.caption("Build 1 � Public company research and evidence-based ICP triage")
st.info("This prototype researches public company pages and scores ICP signals. It does not find contacts or send email.")

raw = st.text_area("Company domains", "stripe.com\nnotion.so\nexample.com", height=110,
                   help="Enter one domain per line. Use only sources you are allowed to access.")
limit = st.slider("Maximum companies in this run", min_value=1, max_value=10, value=3)

if st.button("Research and score", type="primary"):
    domains, invalid = [], []
    for line in raw.splitlines():
        if not line.strip():
            continue
        try:
            domain = normalize_domain(line)
            if domain not in domains:
                domains.append(domain)
        except ValueError as exc:
            invalid.append(str(exc))
    if invalid:
        for msg in invalid:
            st.warning(msg)
    if not domains:
        st.error("Add at least one valid domain.")
    else:
        results = []
        progress = st.progress(0, text="Starting bounded research.")
        for idx, domain in enumerate(domains[:limit]):
            progress.progress((idx + 1) / min(len(domains), limit), text=f"Researching {domain}")
            research = fetch_site(domain)
            result = assess(research["text"])
            results.append({"domain": domain, "score": result.score, "status": result.status,
                            "pages_found": len(research["pages"]), "evidence_groups": result.evidence_count,
                            "research": research, "assessment": result})
        progress.empty()
        st.session_state["results"] = results

if "results" in st.session_state:
    results = st.session_state["results"]
    table = pd.DataFrame([{k: r[k] for k in ("domain", "score", "status", "pages_found", "evidence_groups")} for r in results])
    st.subheader("Shortlist")
    st.dataframe(table, use_container_width=True, hide_index=True)
    csv = table.to_csv(index=False).encode("utf-8")
    st.download_button("Download shortlist CSV", csv, "sprinto_shortlist.csv", "text/csv")
    for r in results:
        with st.expander(f"{r['domain']} � {r['status']} � {r['score']}/100"):
            st.caption(r["assessment"].note)
            cols = st.columns(3)
            for i, (name, signal) in enumerate(r["assessment"].signals.items()):
                cols[i % 3].metric(name.replace("_", " ").title(), f"{signal['points']}/{signal['max']}")
                if signal["evidence"]:
                    cols[i % 3].caption("Matched: " + ", ".join(signal["evidence"]))
            st.markdown("**Sources**")
            for page in r["research"]["pages"]:
                st.write(f"- [{page['title'] or page['url']}]({page['url']})")
            if r["research"]["errors"]:
                st.caption("Some pages could not be fetched: " + "; ".join(r["research"]["errors"]))
            st.text_area("Extracted public-page text (for review)", r["research"]["text"][:8000], height=150, key="text_" + r["domain"])
