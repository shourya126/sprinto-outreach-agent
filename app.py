import os
import json
import pandas as pd
import streamlit as st
from qualification import assess
from research import normalize_domain, fetch_site
from demo_data import demo_sites
from contacts import rank_candidates, finalize_contact
from demo_contacts import DEMO_CONTACTS, demo_verify
from drafting import render as render_drafting
from hunter import domain_search, verify_email, HunterError

st.set_page_config(page_title="Sprinto Outreach | Build 3A", layout="wide")
st.title("Company intelligence")
st.caption("Sprinto outreach prototype / Build 3A")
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
    st.session_state["contact_results"] = {}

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

    st.divider()
    st.header("Decision-maker discovery")
    eligible = {r["domain"]: r for r in results if r["status"] == "Qualified"}
    if not eligible:
        st.info("No qualified companies yet. Resolve company review flags before finding contacts.")
    else:
        demo = st.session_state["run_mode"] == "Offline demo"
        domain = st.selectbox("Qualified company", list(eligible))
        with st.form("contact_search"):
            size = st.selectbox("Confirmed company size", ["Unknown / 50 or more", "Fewer than 50 employees"])
            st.caption("For small companies, prioritize technology leadership and then founder/CEO. Otherwise follow the four-tier decision-maker ladder.")
            key = ""
            if not demo:
                key = st.text_input("Hunter API key (optional if environment variable is set)", type="password")
                st.caption("One domain search (up to 10 named work contacts), then one verification for the highest-ranked eligible candidate. Hunter may consume credits. No emails are sent.")
            else:
                st.caption("Fictional contacts and simulated verification; no API calls.")
            search = st.form_submit_button("Find and verify decision-maker", type="primary")
        if search:
            record = eligible[domain]
            output = {"candidates": [], "brief": None, "message": ""}
            try:
                token = key.strip() or os.getenv("HUNTER_API_KEY", "")
                rows = DEMO_CONTACTS.get(domain, []) if demo else domain_search(domain, token)
                candidates = rank_candidates(rows, domain, size == "Fewer than 50 employees")
                output["candidates"] = candidates
                if not candidates:
                    output["message"] = "No named contact matches the decision-maker ladder. Human review required."
                else:
                    selected = candidates[0]
                    if not selected["sources"]:
                        output["message"] = "No public source reported for the highest-ranked contact. Verify manually before proceeding."
                        verification = {"status": "unknown"}
                    else:
                        try:
                            verification = demo_verify(selected["email"]) if demo else verify_email(selected["email"], token)
                        except HunterError as exc:
                            verification = {"status": "unknown"}
                            output["message"] = str(exc)
                    output["brief"] = finalize_contact(selected, verification, record["research"], record["assessment"], demo)
            except HunterError as exc:
                output["message"] = str(exc)
            st.session_state.setdefault("contact_results", {})[domain] = output

        output = st.session_state.get("contact_results", {}).get(domain)
        if output:
            if output["message"]:
                st.warning(output["message"])
            if output["candidates"]:
                st.markdown("**Ranked candidates**")
                st.dataframe(pd.DataFrame([{k: c[k] for k in ("tier", "name", "role", "reason", "confidence", "source_status")} for c in output["candidates"]]), hide_index=True)
            brief = output["brief"]
            if brief:
                st.subheader("Selected contact and research brief")
                a, b, c = st.columns(3)
                a.metric("Contact", brief["contact_name"])
                b.metric("Verification", brief["verification"])
                c.metric("Status", brief["status"])
                st.write("**Role:**", brief["job_title"])
                st.write("**Work email:**", brief["work_email"])
                st.write("**Selection reason:**", brief["selection_reason"])
                st.caption(brief["context_note"])
                st.markdown("**Provider-reported sources**")
                for source in brief["contact_sources"]:
                    st.write(source["url"], "Last seen:", source["last_seen"])
                st.markdown("**Professional mentions in researched company pages**")
                if brief["professional_mentions"]:
                    for mention in brief["professional_mentions"]:
                        st.caption(mention["quote"])
                        st.write(mention["source"])
                else:
                    st.caption("No independent named mention found; confirm role and current employment manually.")
                st.markdown("**Company context for personalization**")
                for evidence in brief["company_signals"]:
                    st.caption(evidence["quote"])
                    st.write(evidence["source"])
                st.write("Suggested angle (hypothesis):", brief["suggested_angle"])
                st.download_button("Download contact research brief (JSON)", json.dumps(brief, indent=2),
                                   f"{domain}_contact_brief.json", "application/json")

                render_drafting(brief)
