import streamlit as st
import json
import os
import pandas as pd

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Company Intelligence",
    page_icon="🏢",
    layout="wide",
    initial_sidebar_state="expanded"
)

FILE_PATH = "output/company_intelligence.json"


# --------------------------------------------------
# CUSTOM CSS
# --------------------------------------------------

st.markdown("""
<style>

.stApp {
    background-color: #0b1120;
    color: #f1f5f9;
}

[data-testid="stSidebar"] {
    background-color: #111827;
    border-right: 1px solid #263247;
}

.main-title {
    font-size: 34px;
    font-weight: 800;
    color: #f8fafc;
    margin-bottom: 2px;
}

.subtitle {
    color: #94a3b8;
    font-size: 14px;
    margin-bottom: 25px;
}

.metric-card {
    background: linear-gradient(135deg, #17243a, #111827);
    border: 1px solid #2b3b53;
    padding: 20px;
    border-radius: 14px;
    min-height: 115px;
}

.metric-label {
    color: #94a3b8;
    font-size: 13px;
}

.metric-value {
    color: #f8fafc;
    font-size: 30px;
    font-weight: 800;
    margin-top: 8px;
}

.section-title {
    font-size: 21px;
    font-weight: 700;
    color: #f8fafc;
    margin-top: 20px;
    margin-bottom: 12px;
}

.info-card {
    background: #151f31;
    border: 1px solid #29384f;
    border-radius: 12px;
    padding: 18px;
    margin-bottom: 12px;
}

.small-label {
    color: #94a3b8;
    font-size: 12px;
}

.company-name {
    font-size: 24px;
    font-weight: 750;
    color: #f8fafc;
}

.status-success {
    color: #34d399;
    font-weight: 700;
}

.status-failed {
    color: #fb7185;
    font-weight: 700;
}

div[data-testid="stMetric"] {
    background: #151f31;
    border: 1px solid #29384f;
    padding: 16px;
    border-radius: 12px;
}

a {
    color: #60a5fa !important;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

@st.cache_data
def load_data(file_path, modified_time):
    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)


if not os.path.exists(FILE_PATH):
    st.error("Output file not found. Please run python main.py first.")
    st.stop()

try:
    raw_data = load_data(FILE_PATH, os.path.getmtime(FILE_PATH))
except Exception as error:
    st.error(f"Unable to read JSON file: {error}")
    st.stop()

if isinstance(raw_data, list):
    companies = raw_data
elif isinstance(raw_data, dict):
    companies = raw_data.get("companies", [])
else:
    companies = []

if not isinstance(companies, list):
    st.error("Invalid company data format.")
    st.stop()


# --------------------------------------------------
# DATA HELPERS
# --------------------------------------------------

successful = [
    c for c in companies
    if isinstance(c, dict) and c.get("status") == "success"
]

failed = [
    c for c in companies
    if isinstance(c, dict) and c.get("status") == "failed"
]


def safe_list(value):
    return value if isinstance(value, list) else []


def safe_text(value, default="Not available"):
    if value is None or value == "":
        return default
    return str(value)


def get_linkedin_candidates(company):
    return safe_list(company.get("linkedin_candidates"))


def get_founders(company):
    return safe_list(company.get("founder_discovery"))


def get_leadership(company):
    return safe_list(company.get("leadership"))


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.markdown("## 🏢 CompanyIntel")

    st.caption("AI-powered company research platform")

    st.divider()

    page = st.radio(
        "NAVIGATION",
        [
            "Dashboard",
            "Company Explorer",
            "Founder Intelligence",
            "Company Comparison"
        ]
    )

    st.divider()

    st.markdown("### DATA STATUS")

    st.success(f"{len(successful)} successful")

    st.error(f"{len(failed)} failed")

    if st.button("🔄 Refresh Data", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

    st.caption("Powered by Python, Groq AI and Streamlit")


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.markdown(
    '<div class="main-title">Company Intelligence Platform</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Discover companies, founders, leadership and professional connections.</div>',
    unsafe_allow_html=True
)


# --------------------------------------------------
# DASHBOARD PAGE
# --------------------------------------------------

if page == "Dashboard":

    st.markdown("## Overview")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Total Companies", len(companies))

    with col2:
        st.metric("Successful", len(successful))

    with col3:
        st.metric("Failed", len(failed))

    with col4:
        total_founders = sum(
            len(get_founders(c)) for c in successful
        )
        st.metric("Discovered Founders", total_founders)

    st.divider()

    st.markdown("### Analyzed Companies")

    if successful:

        cols = st.columns(2)

        for index, company in enumerate(successful):

            with cols[index % 2]:

                domain = safe_text(
                    company.get("company_domain")
                )

                confidence = company.get("confidence_score", 0)

                try:
                    confidence = float(confidence)
                except (ValueError, TypeError):
                    confidence = 0

                confidence = max(0, min(1, confidence))

                with st.container(border=True):

                    st.markdown(f"### 🌐 {domain}")

                    st.write(
                        safe_text(
                            company.get("company_overview"),
                            "No company overview available."
                        )
                    )

                    st.progress(confidence)

                    st.caption(
                        f"Extraction confidence: {confidence:.0%}"
                    )

                    st.caption(
                        f"Leadership members: "
                        f"{len(get_leadership(company))}"
                    )

    else:
        st.info("No successful company analyses available.")

    if failed:

        st.divider()
        st.markdown("### Failed Analyses")

        for company in failed:
            st.error(
                f"{company.get('company_domain', 'Unknown')}: "
                f"{company.get('error', 'Unknown error')}"
            )


# --------------------------------------------------
# COMPANY EXPLORER
# --------------------------------------------------

elif page == "Company Explorer":

    st.markdown("## Company Explorer")

    if not successful:
        st.warning("No successful companies available.")
        st.stop()

    company_names = [
        c.get("company_domain", f"Company {i+1}")
        for i, c in enumerate(successful)
    ]

    selected = st.selectbox(
        "Select company",
        company_names
    )

    company = successful[company_names.index(selected)]

    st.markdown(
        f'<div class="company-name">🌐 {selected}</div>',
        unsafe_allow_html=True
    )

    st.divider()

    overview_tab, audience_tab, contacts_tab, leadership_tab, sources_tab = st.tabs(
        [
            "Overview",
            "Target Audience",
            "Contacts",
            "Leadership",
            "Sources"
        ]
    )

    with overview_tab:

        st.markdown("### Company Overview")

        st.write(
            safe_text(
                company.get("company_overview"),
                "No overview available."
            )
        )

        confidence = company.get("confidence_score", 0)

        try:
            confidence = max(0, min(1, float(confidence)))
        except (ValueError, TypeError):
            confidence = 0

        st.markdown("### AI Confidence Score")

        st.progress(confidence)

        st.write(f"{confidence:.0%}")

    with audience_tab:

        st.markdown("### Ideal Target Audience")

        audience = safe_list(company.get("target_audience"))

        if audience:
            for item in audience:
                st.markdown(f"- {item}")
        else:
            st.info("No audience information found.")

    with contacts_tab:

        st.markdown("### Contact Information")

        contacts = safe_list(company.get("contact_points"))

        if contacts:
            for contact in contacts:
                st.markdown(f"- {contact}")
        else:
            st.info("No contact information found.")

    with leadership_tab:

        st.markdown("### Company Leadership")

        leaders = get_leadership(company)

        if leaders:

            for leader in leaders:

                with st.container(border=True):

                    st.markdown(
                        f"**{safe_text(leader.get('name'))}**"
                    )

                    st.write(
                        safe_text(leader.get("role"))
                    )

                    url = leader.get("linkedin_url", "")

                    if url:
                        st.link_button(
                            "View LinkedIn Profile",
                            url
                        )
                    else:
                        st.caption(
                            "No direct LinkedIn URL found."
                        )

        else:
            st.info("No leadership information found.")

    with sources_tab:

        st.markdown("### Research Sources")

        for source in safe_list(company.get("sources")):

            st.markdown(f"- {source}")

    st.divider()

    st.download_button(
        "⬇️ Download Company Report",
        data=json.dumps(company, indent=4, ensure_ascii=False),
        file_name=f"{selected}.json",
        mime="application/json"
    )


# --------------------------------------------------
# FOUNDER INTELLIGENCE
# --------------------------------------------------

elif page == "Founder Intelligence":

    st.markdown("## Founder Intelligence Center")

    if not successful:
        st.warning("No successful company analyses available.")
        st.stop()

    for company in successful:

        domain = company.get("company_domain", "Unknown")

        st.markdown(f"### 🌐 {domain}")

        founders = get_founders(company)
        leadership = get_leadership(company)
        candidates = get_linkedin_candidates(company)

        if founders:

            st.markdown("#### Discovered Founders")

            for founder in founders:

                with st.container(border=True):

                    st.markdown(
                        f"**{safe_text(founder.get('name'))}**"
                    )

                    st.write(
                        safe_text(founder.get("role"))
                    )

                    st.caption(
                        safe_text(
                            founder.get("evidence"),
                            "No supporting evidence available."
                        )
                    )

                    source = founder.get("source_url", "")

                    if source.startswith(("https://", "http://")):
                        st.link_button(
                            "View Evidence Source",
                            source
                        )

        if leadership:

            st.markdown("#### Existing Leadership")

            for leader in leadership:

                st.write(
                    f"**{safe_text(leader.get('name'))}** — "
                    f"{safe_text(leader.get('role'))}"
                )

        if candidates:

            st.markdown("#### LinkedIn Search Candidates")

            for candidate in candidates:

                with st.container(border=True):

                    st.markdown(
                        f"**{safe_text(candidate.get('person_name'))}**"
                    )

                    st.write(
                        safe_text(candidate.get("title"))
                    )

                    st.caption(
                        safe_text(candidate.get("snippet"))
                    )

                    url = candidate.get("linkedin_url", "")

                    if url.startswith(("https://", "http://")):
                        st.link_button(
                            "Open LinkedIn Profile",
                            url
                        )

                    st.warning(
                        "Search result — identity not independently verified."
                    )

        if not founders and not candidates and not leadership:
            st.info("No founder or leadership information found.")

        st.divider()


# --------------------------------------------------
# COMPANY COMPARISON
# --------------------------------------------------

elif page == "Company Comparison":

    st.markdown("## Company Comparison")

    if len(successful) < 2:
        st.info("At least two successful companies are required.")
        st.stop()

    domains = [
        c.get("company_domain", f"Company {i+1}")
        for i, c in enumerate(successful)
    ]

    selected_companies = st.multiselect(
        "Choose companies to compare",
        domains,
        default=domains[:min(3, len(domains))]
    )

    comparison = [
        c for c in successful
        if c.get("company_domain") in selected_companies
    ]

    if comparison:

        comparison_data = []

        for company in comparison:

            confidence = company.get("confidence_score", 0)

            try:
                confidence = float(confidence)
            except (ValueError, TypeError):
                confidence = 0

            comparison_data.append({
                "Company": company.get("company_domain"),
                "Leadership": len(get_leadership(company)),
                "Discovered Founders": len(get_founders(company)),
                "LinkedIn Candidates": len(get_linkedin_candidates(company)),
                "Target Audience Segments": len(
                    safe_list(company.get("target_audience"))
                ),
                "Confidence": f"{confidence:.0%}"
            })

        df = pd.DataFrame(comparison_data)

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

        st.markdown("### Company Overview Comparison")

        for company in comparison:

            with st.container(border=True):

                st.markdown(
                    f"**{company.get('company_domain')}**"
                )

                st.write(
                    safe_text(company.get("company_overview"))
                )
