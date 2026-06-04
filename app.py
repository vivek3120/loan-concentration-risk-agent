import pandas as pd
import streamlit as st

st.set_page_config(page_title="Loan Concentration Risk Copilot", layout="wide")

@st.cache_data
def load_data():
    return pd.read_csv("loan_concentration_scored.csv")

df = load_data()
st.title("AI-Powered Loan Concentration Risk Copilot")
st.caption("Free Streamlit copilot using Microsoft Fabric scored output.")

tab1, tab2, tab3 = st.tabs(["Risk Overview", "Copilot", "Segment Explorer"])

with tab1:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Segments", len(df))
    c2.metric("High Risk Segments", int((df["risk_band"] == "High").sum()))
    c3.metric("Max Risk Score", f"{df['concentration_risk_score'].max():.1f}")
    c4.metric("Total Exposure", f"€{df['total_outstanding_balance'].sum()/1_000_000:.1f}M")
    st.dataframe(df.sort_values("concentration_risk_score", ascending=False).head(10), use_container_width=True)

with tab2:
    st.subheader("Ask the Risk Copilot")
    q = st.text_input("Question", placeholder="Example: Which dealer segment should risk team review first?")
    def answer(q):
        q = q.lower()
        if "dealer" in q:
            d = df[df["segment_type"].str.contains("Dealer", case=False, na=False)]
            top = d.sort_values("concentration_risk_score", ascending=False).iloc[0]
            return f"Top dealer risk: **{top.segment_name}** with score **{top.concentration_risk_score:.1f}**. Portfolio share: **{top.portfolio_share_pct:.2f}%**. Action: {top.recommended_action}"
        if "used" in q or "auto" in q:
            d = df[df["segment_name"].str.contains("Used|Auto", case=False, na=False)]
            top = d.sort_values("concentration_risk_score", ascending=False).iloc[0]
            return f"Most concerning auto/used segment: **{top.segment_name}**. Score **{top.concentration_risk_score:.1f}**, avg LTV **{top.avg_frontend_ltv:.1f}%**, avg DTI **{top.avg_dti_ratio:.1f}%**. Action: {top.recommended_action}"
        if "summary" in q or "executive" in q:
            high = int((df["risk_band"]=="High").sum())
            top = df.sort_values("concentration_risk_score", ascending=False).iloc[0]
            return f"Executive summary: There are **{high} high-risk concentration segments**. Highest risk is **{top.segment_name}** with score **{top.concentration_risk_score:.1f}**. Risk drivers include concentration share, credit quality, LTV/DTI, delinquency, and charge-off behavior."
        top = df.sort_values("concentration_risk_score", ascending=False).iloc[0]
        return f"Highest risk segment is **{top.segment_name}** with score **{top.concentration_risk_score:.1f}**. Action: {top.recommended_action}"
    if q:
        st.markdown(answer(q))

with tab3:
    bands = st.multiselect("Risk band", sorted(df["risk_band"].unique()), default=sorted(df["risk_band"].unique()))
    st.dataframe(df[df["risk_band"].isin(bands)].sort_values("concentration_risk_score", ascending=False), use_container_width=True)