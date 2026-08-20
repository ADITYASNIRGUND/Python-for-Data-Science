import streamlit as st
import pandas as pd
from pandas_profiling import ProfileReport
import streamlit.components.v1 as components
import tempfile
import os

st.set_page_config(
    page_title="Automated EDA with pandas-profiling",
    page_icon="📊",
    layout="wide",
)

st.title("📊 Automated EDA Report Generator")
st.markdown(
    """
    Upload a dataset (**CSV** or **Excel**) and get an instant, interactive
    profiling report — summary statistics, missing values, correlations,
    distributions, and more — powered by **pandas-profiling**.
    """
)

st.sidebar.header("⚙️ Settings")

uploaded_file = st.sidebar.file_uploader(
    "Upload your dataset",
    type=["csv", "xlsx", "xls"],
    help="Supports CSV and Excel files",
)

report_mode = st.sidebar.selectbox(
    "Report depth",
    options=["Minimal (fast)", "Full (detailed)"],
    index=0,
    help="Minimal mode skips expensive computations (correlations, "
    "interactions) for faster results on large datasets.",
)

sample_rows = st.sidebar.checkbox(
    "Use a sample of the data (first 5,000 rows)",
    value=False,
    help="Useful for very large files to speed up report generation.",
)

@st.cache_data
def load_data(file):
    name = file.name.lower()
    if name.endswith(".csv"):
        return pd.read_csv(file)
    elif name.endswith((".xlsx", ".xls")):
        return pd.read_excel(file)
    else:
        raise ValueError("Unsupported file type")

@st.cache_resource(show_spinner=False)
def generate_report(df: pd.DataFrame, minimal: bool):
    profile = ProfileReport(
        df,
        title="Dataset Profiling Report",
        explorative=not minimal,
        minimal=minimal,
    )
    return profile

if uploaded_file is not None:
    try:
        df = load_data(uploaded_file)
    except Exception as e:
        st.error(f"Could not read the file: {e}")
        st.stop()

    if sample_rows and len(df) > 5000:
        df = df.head(5000)
        st.info("Using the first 5,000 rows for faster processing.")

    st.subheader("🔍 Dataset Preview")
    st.dataframe(df.head(10), use_container_width=True)

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Rows", f"{df.shape[0]:,}")
    col2.metric("Columns", f"{df.shape[1]:,}")
    col3.metric("Missing cells", f"{int(df.isna().sum().sum()):,}")
    col4.metric("Duplicate rows", f"{int(df.duplicated().sum()):,}")

    # ── Pie chart: Duplicates vs Unique rows with percentage ──────
    duplicate_count = int(df.duplicated().sum())
    unique_count = len(df) - duplicate_count
    total = len(df)

    unique_pct = round((unique_count / total) * 100, 2)
    duplicate_pct = round((duplicate_count / total) * 100, 2)

    pie_df = pd.DataFrame({
        "Category": [
            f"Unique Rows ({unique_pct}%)",
            f"Duplicate Rows ({duplicate_pct}%)"
        ],
        "Count": [unique_count, duplicate_count],
        "Percentage": [unique_pct, duplicate_pct],
    })

    st.subheader("🥧 Duplicates vs Unique Rows")

    col_pie, col_info = st.columns([2, 1])

    with col_pie:
        st.vega_lite_chart(
            pie_df,
            {
                "mark": {"type": "arc", "tooltip": True, "outerRadius": 150},
                "encoding": {
                    "theta": {"field": "Count", "type": "quantitative"},
                    "color": {
                        "field": "Category",
                        "type": "nominal",
                        "scale": {"range": ["#4CAF50", "#F44336"]},
                        "legend": {"title": "Row Type"},
                    },
                    "tooltip": [
                        {"field": "Category", "type": "nominal", "title": "Type"},
                        {"field": "Count", "type": "quantitative", "title": "Row Count"},
                        {"field": "Percentage", "type": "quantitative", "title": "Percentage (%)", "format": ".2f"},
                    ],
                },
                "view": {"stroke": None},
            },
            use_container_width=True,
        )

    with col_info:
        st.markdown("### 📋 Summary")
        st.markdown(f"""
        | | |
        |---|---|
        | **Total Rows** | {total:,} |
        | ✅ **Unique** | {unique_count:,} ({unique_pct}%) |
        | ❌ **Duplicates** | {duplicate_count:,} ({duplicate_pct}%) |
        """)
    # ─────────────────────────────────────────────────────────────

    st.divider()

    if st.button("🚀 Generate Profiling Report", type="primary"):
        with st.spinner("Generating report... this may take a moment for larger datasets."):
            minimal = report_mode.startswith("Minimal")
            profile = generate_report(df, minimal)
            report_html = profile.to_html()

        st.subheader("📈 Profiling Report")
        components.html(report_html, height=1000, scrolling=True)

        st.divider()
        st.subheader("⬇️ Download Report")

        st.download_button(
            label="Download Report as HTML",
            data=report_html,
            file_name="profiling_report.html",
            mime="text/html",
        )

else:
    st.info("👈 Upload a CSV or Excel file from the sidebar to get started.")
    st.markdown(
        """
        **What you'll get in the report:**
        - Overview of variables, types, and missing values
        - Descriptive statistics for each column
        - Correlation matrices (Pearson, Spearman, etc.)
        - Distribution plots and histograms
        - Duplicate row detection
        - Alerts for high cardinality, skewness, zeros, etc.
        """
    )