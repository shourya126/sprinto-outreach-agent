import pandas as pd
import streamlit as st
from qualification import assess
from research import normalize_domain, fetch_site
from demo_data import demo_sites

st.set_page_config(page_title="Sprinto Outreach | Build 2A", layout="wide")
st.title("Company intelligence")
st.caption("Sprinto outreach prototype / Build 2A")
mode = st.radio("Research mode", ["Offline demo", "Live public websites"], horizontal=True)
st.caption("Offline mode uses fictional companies. Live mode tries up to five pages per company and checks robots.txt first.")
if mode == "Live public websites":
    raw = st.text_area("Company domains (one per line)", "stripe.com\nnotion.so", height=100)
    limit = st.slider("Maximum companies to research", 1, 10, 3)
else:
    st.info("The four demo companies and their evidence are synthetic; no live leads are being researched.")

if st.button("Research and score", type="primary"):
    if mode == "Offline demo":
        data = demo_sites()
    else:
        domains = []
        for line in raw.splitlines():
            if not line.strip():
                continue
            try:
                domain = normalize_domain(line)
                if domain not in domains:
                    domains.append(domain)
            except ValueError as exc:
                st.warning(str(exc))
        data = []
        if not domains:
            st.error("Add at least one valid domain.")
        else:
            progress = st.progress(0, text="Starting research")
            for idx, domain in enumerate(domains[:limit]):
                progress.progress(idx / min(len(domains), limit), text=f"Researching {domain}")
                data.append(fetch_site(domain))
            progress.empty()
    results = []
    for site in data:
        result = assess(site["pages"])
        results.append({"domain": site["domain"], "score": result.score, "status": result.status,
                        "pages_found": len(site["pages"]), "evidence_groups": result.evidence_count,
                        "research": site, "assessment": result})
    order = {"Qualified": 0, "Review": 1, "Drop": 2}
    st.session_state["results"] = sorted(results, key=lambda x: (order[x["status"]], -x["score"]))
    st.session_state["run_mode"] = mode

if st.session_state.get("results"):
    results = st.session_state["results"]
    st.subheader(f"Shortlist ({st.session_state['run_mode']})")
    cards = st.columns(3)
    for card, status in zip(cards, ("Qualified", "Review", "Drop")):
        card.metric(status, sum(r["status"] == status for r in results))
    table = pd.DataFrame([{k: r[k] for k in ("domain", "score", "status", "pages_found", "evidence_groups")} for r in results])
    st.dataframe(table, use_container_width=True, hide_index=True)
    st.download_button("Download shortlist CSV", table.to_csv(index=False).encode("utf-8"),
                       "sprinto_shortlist.csv", "text/csv")
    st.markdown("### Evidence and decision log")
    for r in results:
        with st.expander(f"{r['domain']} | {r['status']} | {r['score']}/100"):
            assessment = r["assessment"]
            st.write(assessment.note)
            st.markdown("**ICP facts**")
            for name, evidence in assessment.facts.items():
                st.write(f"{name.replace('_', ' ').title()}: {'Evidence found' if evidence else 'Unknown / not observed'}")
                for e in evidence:
                    st.caption(e["quote"])
                    st.markdown(f"[Source]({e['source']})")
            st.markdown("**100-point weighted rubric**")
            for name, signal in assessment.signals.items():
                st.write(f"{name.replace('_', ' ').title()}: {signal['points']}/{signal['max']}")
                for evidence in signal["evidence"]:
                    st.caption(evidence["quote"])
                    st.markdown(f"[Source]({evidence['source']})")
            st.markdown("**Research trace**")
            if r["research"]["trace"]:
                st.dataframe(pd.DataFrame(r["research"]["trace"]), hide_index=True)
            if r["research"]["errors"]:
                for error in r["research"]["errors"]:
                    st.warning(error)
            st.caption("Text patterns are screening evidence, not verified claims; confirm context before proceeding.")