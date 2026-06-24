import streamlit as st
import pandas as pd
import plotly.express as px
import os

from main import (
    scrape_data,
    build_processed_dataset,
    generate_charts,
    generate_ppt
)

from utils.excel_writer import ExcelWriter

# =====================================================
# PAGE CONFIG
# =====================================================

st.set_page_config(
    page_title="Financial Research Dashboard",
    page_icon="📈",
    layout="wide"
)

# =====================================================
# CUSTOM CSS
# =====================================================

st.markdown("""
<style>

.main {
    padding-top: 1rem;
}

[data-testid="stMetric"] {
    background-color: #f8f9fa;
    border-radius: 12px;
    padding: 15px;
    border: 1px solid #e6e6e6;
}

</style>
""", unsafe_allow_html=True)

# =====================================================
# HEADER
# =====================================================

st.title("📈 Financial Research Automation Dashboard")

st.markdown("""
Automated platform for:

- Financial data scraping
- Quarterly result analysis
- Company comparison
- Excel report generation
- PowerPoint research report generation
""")

# =====================================================
# SIDEBAR
# =====================================================

st.sidebar.title("Controls")

run_pipeline = st.sidebar.button(
    "🚀 Run Analysis",
    use_container_width=True
)

# =====================================================
# PIPELINE EXECUTION
# =====================================================

if run_pipeline:

    progress = st.progress(0)

    status = st.empty()

    try:

        excel = ExcelWriter()

        status.info("🔍 Scraping company data...")
        scrape_data(excel)

        progress.progress(25)

        status.info("📊 Building summary dataset...")
        summary = build_processed_dataset(excel)

        progress.progress(50)

        status.info("📈 Generating charts...")
        generate_charts(summary)

        progress.progress(75)

        status.info("📄 Generating PowerPoint report...")
        generate_ppt(summary)

        os.makedirs("reports", exist_ok=True)

        excel_path = "reports/Financial_Data.xlsx"

        excel.save(excel_path)

        progress.progress(100)

        status.success("✅ Analysis Completed Successfully")

        st.session_state["summary"] = summary

    except Exception as e:
        st.error(f"Error: {e}")

# =====================================================
# DISPLAY DASHBOARD
# =====================================================

if "summary" in st.session_state:

    summary = st.session_state["summary"]

    st.divider()

    st.subheader("📊 Key Metrics")

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        st.metric(
            "Companies",
            len(summary)
        )

    with c2:
        st.metric(
            "Highest Revenue",
            f"₹ {summary['Revenue'].max():,.0f} Cr"
        )

    with c3:
        st.metric(
            "Highest Net Profit",
            f"₹ {summary['Net Profit'].max():,.0f} Cr"
        )

    with c4:
        st.metric(
            "Highest OPM",
            f"{summary['OPM'].max():.1f}%"
        )

    st.divider()

    st.subheader("📋 Summary Dataset")

    st.dataframe(
        summary,
        use_container_width=True
    )

    # =====================================================
    # REVENUE CHART
    # =====================================================

    st.subheader("💰 Revenue Comparison")

    revenue_fig = px.bar(
        summary,
        x="Company",
        y="Revenue",
        text_auto=True,
        title="Revenue Comparison"
    )

    st.plotly_chart(
        revenue_fig,
        use_container_width=True
    )

    # =====================================================
    # NET PROFIT CHART
    # =====================================================

    st.subheader("🏆 Net Profit Comparison")

    profit_fig = px.bar(
        summary,
        x="Company",
        y="Net Profit",
        text_auto=True,
        title="Net Profit Comparison"
    )

    st.plotly_chart(
        profit_fig,
        use_container_width=True
    )

    # =====================================================
    # OPM CHART
    # =====================================================

    st.subheader("📈 Operating Margin Comparison")

    opm_fig = px.bar(
        summary,
        x="Company",
        y="OPM",
        text_auto=True,
        title="Operating Margin Comparison"
    )

    st.plotly_chart(
        opm_fig,
        use_container_width=True
    )

    # =====================================================
    # GROWTH CHART
    # =====================================================

    st.subheader("🚀 Revenue Growth %")

    growth_fig = px.bar(
        summary,
        x="Company",
        y="Revenue Growth %",
        text_auto=True,
        title="Revenue Growth Comparison"
    )

    st.plotly_chart(
        growth_fig,
        use_container_width=True
    )

    # =====================================================
    # DOWNLOAD SECTION
    # =====================================================

    st.divider()

    st.subheader("📥 Download Reports")

    col1, col2 = st.columns(2)

    with col1:

        excel_path = "reports/Financial_Data.xlsx"

        if os.path.exists(excel_path):

            with open(excel_path, "rb") as file:

                st.download_button(
                    label="📊 Download Excel Report",
                    data=file,
                    file_name="Financial_Data.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )

    with col2:

        ppt_path = "reports/Financial_Research_Report.pptx"

        if os.path.exists(ppt_path):

            with open(ppt_path, "rb") as file:

                st.download_button(
                    label="📄 Download PowerPoint Report",
                    data=file,
                    file_name="Financial_Research_Report.pptx",
                    mime="application/vnd.openxmlformats-officedocument.presentationml.presentation"
                )

