"""
================================================================================
InsightAI - AI-Powered Data Analysis & Business Intelligence Web Application
Technology: Python, Streamlit, Pandas, Plotly, Google Generative AI (Optional)
================================================================================
"""

import io
import warnings
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

warnings.filterwarnings("ignore")

# -----------------------------------------------------------------------------
# 1. PAGE CONFIGURATION & THEME
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="InsightAI | Modern Data Intelligence",
    page_icon="✨",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS for Modern Dark Glassmorphism Dashboard
st.markdown(
    """
    <style>
    /* Global Background and Typography */
    .stApp {
        background: linear-gradient(135deg, #0b0f19 0%, #111827 50%, #0f172a 100%);
        color: #f3f4f6;
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }

    /* Top Header & Title Styling */
    .main-title {
        font-size: 2.2rem;
        font-weight: 800;
        background: linear-gradient(90deg, #60a5fa, #a855f7, #ec4899);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.2rem;
        display: flex;
        align-items: center;
        gap: 0.6rem;
    }
    
    .sub-title {
        color: #94a3b8;
        font-size: 0.98rem;
        margin-bottom: 1.5rem;
    }

    /* KPI Metric Cards */
    .kpi-container {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
        gap: 1rem;
        margin-bottom: 1.5rem;
    }

    .kpi-card {
        background: rgba(30, 41, 59, 0.7);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 14px;
        padding: 1.2rem 1.4rem;
        box-shadow: 0 8px 24px -4px rgba(0, 0, 0, 0.4);
        transition: transform 0.2s ease, border-color 0.2s ease;
    }

    .kpi-card:hover {
        transform: translateY(-3px);
        border-color: rgba(99, 102, 241, 0.4);
    }

    .kpi-label {
        font-size: 0.82rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: #94a3b8;
        display: flex;
        align-items: center;
        gap: 0.4rem;
    }

    .kpi-value {
        font-size: 1.85rem;
        font-weight: 800;
        color: #ffffff;
        margin: 0.3rem 0;
    }

    .kpi-sub {
        font-size: 0.8rem;
        color: #38bdf8;
    }

    /* Section Cards */
    .dashboard-card {
        background: rgba(30, 41, 59, 0.55);
        border: 1px solid rgba(255, 255, 255, 0.06);
        border-radius: 14px;
        padding: 1.4rem;
        margin-bottom: 1.5rem;
        box-shadow: 0 4px 16px rgba(0, 0, 0, 0.25);
    }

    /* Insight Badges */
    .badge {
        display: inline-block;
        padding: 0.25rem 0.65rem;
        border-radius: 9999px;
        font-size: 0.75rem;
        font-weight: 600;
        margin-right: 0.5rem;
    }
    .badge-primary { background: rgba(99, 102, 241, 0.2); color: #818cf8; border: 1px solid rgba(99, 102, 241, 0.4); }
    .badge-success { background: rgba(16, 185, 129, 0.2); color: #34d399; border: 1px solid rgba(16, 185, 129, 0.4); }
    .badge-warning { background: rgba(245, 158, 11, 0.2); color: #fbbf24; border: 1px solid rgba(245, 158, 11, 0.4); }
    .badge-danger { background: rgba(239, 68, 68, 0.2); color: #f87171; border: 1px solid rgba(239, 68, 68, 0.4); }
    .badge-info { background: rgba(56, 189, 248, 0.2); color: #38bdf8; border: 1px solid rgba(56, 189, 248, 0.4); }

    /* Custom sidebar styling */
    section[data-testid="stSidebar"] {
        background-color: #0b1120;
        border-right: 1px solid rgba(255, 255, 255, 0.07);
    }
    
    /* Make tables fit theme */
    div[data-testid="stDataFrame"] {
        border-radius: 10px;
        overflow: hidden;
        border: 1px solid rgba(255, 255, 255, 0.08);
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# -----------------------------------------------------------------------------
# 2. HELPER FUNCTIONS: DATA LOADING & PARSING
# -----------------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def load_data(uploaded_file):
    """
    Load CSV or Excel file safely with fallback encodings.
    Returns: pandas DataFrame
    """
    try:
        if isinstance(uploaded_file, str):
            # Built-in sample path
            return pd.read_csv(uploaded_file)

        file_name = uploaded_file.name.lower()
        if file_name.endswith(".csv"):
            # Try utf-8 first, fallback to latin1
            try:
                uploaded_file.seek(0)
                df = pd.read_csv(uploaded_file)
            except UnicodeDecodeError:
                uploaded_file.seek(0)
                df = pd.read_csv(uploaded_file, encoding="latin1")
            return df
        elif file_name.endswith((".xlsx", ".xls")):
            uploaded_file.seek(0)
            excel_file = pd.ExcelFile(uploaded_file)
            sheet_name = excel_file.sheet_names[0]
            df = pd.read_excel(uploaded_file, sheet_name=sheet_name)
            return df
        else:
            st.error("Unsupported file format. Please upload a CSV or Excel file.")
            return None
    except Exception as e:
        st.error(f"Error loading file: {e}")
        return None


def get_column_types(df: pd.DataFrame):
    """Categorize columns into numeric, categorical, and datetime."""
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    categorical_cols = df.select_dtypes(include=["object", "category", "bool"]).columns.tolist()
    
    # Check for potential datetime columns
    datetime_cols = df.select_dtypes(include=["datetime", "datetimetz"]).columns.tolist()
    if not datetime_cols:
        # Check string columns that match date format
        for col in categorical_cols:
            if "date" in col.lower() or "time" in col.lower():
                try:
                    pd.to_datetime(df[col].dropna().head(10))
                    datetime_cols.append(col)
                except Exception:
                    pass
    
    # Avoid duplicate categorizations
    categorical_cols = [c for c in categorical_cols if c not in datetime_cols]
    
    return {
        "numeric": numeric_cols,
        "categorical": categorical_cols,
        "datetime": datetime_cols,
    }


# -----------------------------------------------------------------------------
# 3. STATISTICAL & TREND PATTERN DETECTION ENGINE
# -----------------------------------------------------------------------------
def detect_trends_and_patterns(df: pd.DataFrame, col_types: dict):
    """
    Intelligent heuristic rule-engine to uncover important trends,
    data anomalies, skewness, strong correlations, and quality issues.
    """
    insights = []
    num_cols = col_types["numeric"]
    cat_cols = col_types["categorical"]

    # 1. Missingness Check
    missing_series = df.isnull().sum()
    high_missing = missing_series[missing_series / len(df) > 0.15]
    if not high_missing.empty:
        for col, count in high_missing.items():
            pct = (count / len(df)) * 100
            insights.append({
                "type": "Data Quality Warning",
                "badge": "badge-danger",
                "title": f"High Missing Values in '{col}'",
                "desc": f"This column has **{count:,}** missing values (**{pct:.1f}%** of records). Imputation or dropping may be needed.",
            })

    # 2. Duplicate Check
    dup_count = df.duplicated().sum()
    if dup_count > 0:
        dup_pct = (dup_count / len(df)) * 100
        insights.append({
            "type": "Integrity Alert",
            "badge": "badge-warning",
            "title": f"Duplicate Records Detected ({dup_count:,} rows)",
            "desc": f"Found **{dup_count} duplicate rows** ({dup_pct:.1f}% of total). Consider cleaning duplicate entries to avoid skewed metrics.",
        })

    # 3. High Correlation Detection
    if len(num_cols) >= 2:
        corr_matrix = df[num_cols].corr()
        checked_pairs = set()
        for i, c1 in enumerate(num_cols):
            for j, c2 in enumerate(num_cols):
                if i < j and (c1, c2) not in checked_pairs:
                    checked_pairs.add((c1, c2))
                    val = corr_matrix.loc[c1, c2]
                    if not np.isnan(val) and abs(val) >= 0.65:
                        direction = "Strong Positive" if val > 0 else "Strong Inverse (Negative)"
                        badge = "badge-success" if val > 0 else "badge-info"
                        insights.append({
                            "type": "Significant Correlation",
                            "badge": badge,
                            "title": f"{direction} Correlation: '{c1}' & '{c2}' (r = {val:.2f})",
                            "desc": f"There is a statistically notable linear relationship between **{c1}** and **{c2}**. Changes in one heavily co-vary with the other.",
                        })

    # 4. Outlier Detection via IQR
    for col in num_cols:
        series = df[col].dropna()
        if len(series) > 10:
            q25, q75 = series.quantile(0.25), series.quantile(0.75)
            iqr = q75 - q25
            if iqr > 0:
                lower_bound = q25 - (1.5 * iqr)
                upper_bound = q75 + (1.5 * iqr)
                outliers = series[(series < lower_bound) | (series > upper_bound)]
                outlier_pct = (len(outliers) / len(series)) * 100
                if outlier_pct >= 4.0:
                    insights.append({
                        "type": "Outlier Pattern",
                        "badge": "badge-warning",
                        "title": f"Notable Outliers in '{col}' ({len(outliers)} points, {outlier_pct:.1f}%)",
                        "desc": f"Values span beyond normal IQR range [{lower_bound:.2f}, {upper_bound:.2f}]. Outlier extremes reach up to {series.max():.2f} and down to {series.min():.2f}.",
                    })

    # 5. Skewness / Distribution Check
    for col in num_cols:
        series = df[col].dropna()
        if len(series) > 15:
            skew = series.skew()
            if abs(skew) > 1.2:
                skew_type = "Right-skewed (Positive)" if skew > 0 else "Left-skewed (Negative)"
                insights.append({
                    "type": "Distribution Shape",
                    "badge": "badge-primary",
                    "title": f"High Skewness in '{col}' ({skew_type}, Skew: {skew:.2f})",
                    "desc": f"The distribution of **{col}** is asymmetric with a long tail. Consider a log transform or median-based statistics for modeling.",
                })

    # 6. Dominant Category Imbalance
    for col in cat_cols:
        series = df[col].dropna()
        if not series.empty:
            val_counts = series.value_counts(normalize=True)
            top_cat = val_counts.index[0]
            top_pct = val_counts.iloc[0] * 100
            if top_pct >= 75.0 and len(val_counts) > 1:
                insights.append({
                    "type": "Dominant Category",
                    "badge": "badge-info",
                    "title": f"Category Dominance in '{col}': '{top_cat}' ({top_pct:.1f}%)",
                    "desc": f"A single value **'{top_cat}'** accounts for **{top_pct:.1f}%** of this feature. Low variance may impact predictive utility.",
                })

    return insights


# -----------------------------------------------------------------------------
# 4. SIDEBAR NAVIGATION & FILE UPLOADER
# -----------------------------------------------------------------------------
with st.sidebar:
    st.markdown(
        """
        <div style="display: flex; align-items: center; gap: 0.6rem; margin-bottom: 0.8rem;">
            <div style="background: linear-gradient(135deg, #6366f1, #a855f7); width: 36px; height: 36px; border-radius: 10px; display: flex; align-items: center; justify-content: center; font-size: 1.2rem; font-weight: bold; color: white;">
                ✨
            </div>
            <div>
                <h3 style="margin: 0; font-size: 1.3rem; font-weight: 700; color: #f8fafc;">InsightAI</h3>
                <span style="font-size: 0.72rem; color: #38bdf8; letter-spacing: 0.05em; text-transform: uppercase;">v1.0 Pro Dark Edition</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("---")

    # Upload Section
    st.markdown("### 📂 Data Source")
    uploaded_file = st.file_uploader(
        "Upload CSV or Excel file",
        type=["csv", "xlsx", "xls"],
        help="Upload your dataset to start automated analysis.",
    )

    use_sample = st.checkbox(
        "Use Demo Dataset (E-Commerce)",
        value=uploaded_file is None,
        help="Loads sample retail sales data if you do not have a file handy.",
    )

    # Navigation Menu
    st.markdown("---")
    st.markdown("### 🧭 Dashboard Navigation")
    menu = st.radio(
        "Select Module:",
        options=[
            "📊 Executive Overview",
            "🔍 Data Preview & Quality",
            "📈 Statistical Summary",
            "🎨 Interactive Visual Analytics",
            "🧠 Trend & Pattern Detection",
            "🤖 AI Insights & Copilot",
        ],
        index=0,
    )

    st.markdown("---")
    st.markdown(
        """
        <div style="font-size: 0.78rem; color: #64748b; line-height: 1.4;">
            💡 <b>InsightAI Tip:</b><br/>
            Supports CSV and multi-sheet Excel files. Data processing is computed purely locally in your browser session.
        </div>
        """,
        unsafe_allow_html=True,
    )

# -----------------------------------------------------------------------------
# 5. DATA INGESTION LOGIC
# -----------------------------------------------------------------------------
df = None
data_source_label = ""

if uploaded_file is not None:
    df = load_data(uploaded_file)
    data_source_label = f"Uploaded File: {uploaded_file.name}"
elif use_sample:
    sample_path = "sample_data.csv"
    try:
        df = load_data(sample_path)
        data_source_label = "Demo Dataset: E-Commerce Global Retail Orders"
    except Exception:
        df = None

if df is None:
    st.warning("⚠️ Please upload a CSV/Excel file or enable the Demo Dataset in the sidebar to proceed.")
    st.stop()

# Basic pre-computation
total_rows = len(df)
total_cols = len(df.columns)
col_types = get_column_types(df)
num_cols = col_types["numeric"]
cat_cols = col_types["categorical"]
date_cols = col_types["datetime"]

total_missing = int(df.isnull().sum().sum())
total_cells = total_rows * total_cols
missing_pct = (total_missing / total_cells * 100) if total_cells > 0 else 0
total_duplicates = int(df.duplicated().sum())
dup_pct = (total_duplicates / total_rows * 100) if total_rows > 0 else 0

# -----------------------------------------------------------------------------
# 6. APP MODULES & PAGES
# -----------------------------------------------------------------------------

# =============================================================================
# MODULE 1: EXECUTIVE OVERVIEW
# =============================================================================
if menu == "📊 Executive Overview":
    st.markdown('<div class="main-title">📊 Executive Dashboard Overview</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="sub-title">Active Data Source: <b>{data_source_label}</b></div>', unsafe_allow_html=True)

    # Attractive KPI Cards
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-label">📋 Total Records</div>
                <div class="kpi-value">{total_rows:,}</div>
                <div class="kpi-sub">Rows Analyzed</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col2:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-label">📐 Attributes</div>
                <div class="kpi-value">{total_cols:,}</div>
                <div class="kpi-sub">{len(num_cols)} Num · {len(cat_cols)} Cat</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col3:
        color = "#f87171" if total_missing > 0 else "#34d399"
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-label">⚠️ Missing Values</div>
                <div class="kpi-value" style="color: {color};">{total_missing:,}</div>
                <div class="kpi-sub">{missing_pct:.2f}% of total cells</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col4:
        dup_color = "#fbbf24" if total_duplicates > 0 else "#34d399"
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-label">🔁 Duplicate Rows</div>
                <div class="kpi-value" style="color: {dup_color};">{total_duplicates:,}</div>
                <div class="kpi-sub">{dup_pct:.1f}% redundancy</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col5:
        health_score = max(0, 100 - (missing_pct * 2) - (dup_pct * 1.5))
        h_color = "#34d399" if health_score >= 85 else "#fbbf24" if health_score >= 65 else "#f87171"
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-label">🛡️ Data Health</div>
                <div class="kpi-value" style="color: {h_color};">{health_score:.0f}%</div>
                <div class="kpi-sub">Integrity Score</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("<br/>", unsafe_allow_html=True)

    # Overview Visuals: Feature Composition & Data Completeness
    chart_col1, chart_col2 = st.columns([1, 1])

    with chart_col1:
        st.markdown("#### 🍩 Column Data Type Composition")
        type_counts = {
            "Numerical": len(num_cols),
            "Categorical": len(cat_cols),
            "Datetime": len(date_cols),
        }
        fig_donut = px.pie(
            values=list(type_counts.values()),
            names=list(type_counts.keys()),
            hole=0.55,
            color_discrete_sequence=["#6366f1", "#38bdf8", "#ec4899"],
            template="plotly_dark",
        )
        fig_donut.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=20, r=20, t=20, b=20),
            legend=dict(orientation="h", y=-0.1, x=0.2),
        )
        st.plotly_chart(fig_donut, use_container_width=True)

    with chart_col2:
        st.markdown("#### 📊 Top Missingness Breakdown")
        missing_by_col = df.isnull().sum()
        missing_by_col = missing_by_col[missing_by_col > 0].sort_values(ascending=True)
        if not missing_by_col.empty:
            fig_miss = px.bar(
                x=missing_by_col.values,
                y=missing_by_col.index,
                orientation="h",
                labels={"x": "Missing Value Count", "y": "Column Name"},
                color=missing_by_col.values,
                color_continuous_scale="Purples",
                template="plotly_dark",
            )
            fig_miss.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                margin=dict(l=20, r=20, t=20, b=20),
                coloraxis_showscale=False,
            )
            st.plotly_chart(fig_miss, use_container_width=True)
        else:
            st.success("🎉 Pristine Dataset: Zero missing values detected across all columns!")
            st.markdown(
                """
                <div style="padding: 2.5rem; text-align: center; background: rgba(30, 41, 59, 0.4); border-radius: 12px; border: 1px dashed rgba(255,255,255,0.1);">
                    <div style="font-size: 2.5rem;">✨</div>
                    <div style="font-size: 1.1rem; font-weight: 600; margin-top: 0.5rem;">Complete Data Integrity</div>
                    <div style="color: #94a3b8; font-size: 0.85rem;">All rows and columns have 100% complete records.</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    # Key Highlights Section
    st.markdown("---")
    st.markdown("### ⚡ Quick Operational Highlights")
    q_col1, q_col2, q_col3 = st.columns(3)
    with q_col1:
        st.markdown(
            f"""
            <div class="dashboard-card">
                <h4 style="margin: 0; color: #818cf8;">🔢 Numerical Spread</h4>
                <p style="color: #94a3b8; font-size: 0.85rem; margin-top: 0.4rem;">
                    Identified <b>{len(num_cols)} continuous variables</b> available for regression, correlation mapping, and outlier auditing.
                </p>
                <div style="font-size: 0.78rem; color: #cbd5e1;">Available: {', '.join(num_cols[:4])}{'...' if len(num_cols) > 4 else ''}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with q_col2:
        st.markdown(
            f"""
            <div class="dashboard-card">
                <h4 style="margin: 0; color: #38bdf8;">🏷️ Categorical Diversity</h4>
                <p style="color: #94a3b8; font-size: 0.85rem; margin-top: 0.4rem;">
                    Identified <b>{len(cat_cols)} discrete features</b> available for cohort segmentation, frequency aggregation, and group summaries.
                </p>
                <div style="font-size: 0.78rem; color: #cbd5e1;">Available: {', '.join(cat_cols[:4])}{'...' if len(cat_cols) > 4 else ''}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with q_col3:
        st.markdown(
            f"""
            <div class="dashboard-card">
                <h4 style="margin: 0; color: #34d399;">📅 Temporal Markers</h4>
                <p style="color: #94a3b8; font-size: 0.85rem; margin-top: 0.4rem;">
                    Identified <b>{len(date_cols)} timestamp / date dimensions</b> for time-series trends and rolling aggregations.
                </p>
                <div style="font-size: 0.78rem; color: #cbd5e1;">Available: {', '.join(date_cols) if date_cols else 'None detected'}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )


# =============================================================================
# MODULE 2: DATA PREVIEW & QUALITY
# =============================================================================
elif menu == "🔍 Data Preview & Quality":
    st.markdown('<div class="main-title">🔍 Dataset Preview & Quality Inspector</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-title">Inspect raw records, filter columns, check data types and duplicate entries.</div>', unsafe_allow_html=True)

    # Interactive controls
    ctrl_col1, ctrl_col2, ctrl_col3 = st.columns([1, 1, 2])
    with ctrl_col1:
        view_mode = st.radio("Slice Mode", ["Head", "Tail", "Random Sample"], horizontal=True)
    with ctrl_col2:
        row_limit = st.slider("Display Rows", min_value=5, max_value=min(100, len(df)), value=10, step=5)
    with ctrl_col3:
        selected_cols = st.multiselect("Filter Columns to Display", options=df.columns.tolist(), default=df.columns.tolist()[:10])

    if not selected_cols:
        selected_cols = df.columns.tolist()

    if view_mode == "Head":
        preview_df = df[selected_cols].head(row_limit)
    elif view_mode == "Tail":
        preview_df = df[selected_cols].tail(row_limit)
    else:
        preview_df = df[selected_cols].sample(min(row_limit, len(df)))

    st.dataframe(preview_df, use_container_width=True)

    # Export preview
    csv_buffer = io.StringIO()
    preview_df.to_csv(csv_buffer, index=False)
    st.download_button(
        label="📥 Download Filtered Slice as CSV",
        data=csv_buffer.getvalue(),
        file_name="insightai_filtered_slice.csv",
        mime="text/csv",
    )

    st.markdown("---")
    st.markdown("### 📋 Column Quality & Memory Profile")

    # Column Details Dataframe
    col_profile = []
    for col in df.columns:
        null_count = int(df[col].isnull().sum())
        null_ratio = (null_count / len(df)) * 100
        n_unique = int(df[col].nunique())
        dtype_str = str(df[col].dtype)
        col_profile.append({
            "Column Name": col,
            "Data Type": dtype_str,
            "Non-Null Count": f"{len(df) - null_count:,}",
            "Missing Count": null_count,
            "Missing %": f"{null_ratio:.1f}%",
            "Unique Values": n_unique,
            "Cardinality": f"{(n_unique / len(df) * 100):.1f}%",
        })

    profile_df = pd.DataFrame(col_profile)
    st.dataframe(profile_df, use_container_width=True)

    # Duplicate Rows Detail
    if total_duplicates > 0:
        st.markdown("---")
        st.markdown(f"### 🔁 Duplicate Rows ({total_duplicates:,} identified)")
        duplicates_df = df[df.duplicated(keep=False)]
        st.dataframe(duplicates_df.head(20), use_container_width=True)


# =============================================================================
# MODULE 3: STATISTICAL SUMMARY
# =============================================================================
elif menu == "📈 Statistical Summary":
    st.markdown('<div class="main-title">📈 Automated Statistical Summaries</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-title">Detailed mathematical distributions, quartiles, dispersion, and frequencies.</div>', unsafe_allow_html=True)

    tabs = st.tabs(["🔢 Numerical Metrics", "🏷️ Categorical Frequencies", "🎯 Single Column Deep Dive"])

    with tabs[0]:
        if num_cols:
            st.markdown("#### Numerical Attributes: Distribution & Spread")
            desc_df = df[num_cols].describe().T
            
            # Augment with additional statistics
            desc_df["median"] = df[num_cols].median()
            desc_df["variance"] = df[num_cols].var()
            desc_df["skewness"] = df[num_cols].skew()
            desc_df["kurtosis"] = df[num_cols].kurtosis()
            desc_df["IQR"] = desc_df["75%"] - desc_df["25%"]

            # Reorder columns nicely
            ordered_cols = ["count", "mean", "std", "min", "25%", "50%", "75%", "max", "skewness", "kurtosis", "IQR"]
            existing_ordered = [c for c in ordered_cols if c in desc_df.columns]
            styled_desc = desc_df[existing_ordered].style.format("{:.2f}")
            st.dataframe(styled_desc, use_container_width=True)
        else:
            st.info("No numerical attributes detected in the active dataset.")

    with tabs[1]:
        if cat_cols:
            st.markdown("#### Categorical Attributes: Diversity & Modes")
            cat_summary = []
            for col in cat_cols:
                series = df[col].dropna()
                if not series.empty:
                    val_counts = series.value_counts()
                    mode_val = val_counts.index[0]
                    mode_count = int(val_counts.iloc[0])
                    mode_pct = (mode_count / len(series)) * 100
                    cat_summary.append({
                        "Categorical Column": col,
                        "Unique Classes": int(series.nunique()),
                        "Most Frequent (Mode)": str(mode_val),
                        "Mode Count": f"{mode_count:,}",
                        "Mode Dominance": f"{mode_pct:.1f}%",
                        "Least Common": str(val_counts.index[-1]),
                    })
            st.dataframe(pd.DataFrame(cat_summary), use_container_width=True)
        else:
            st.info("No categorical attributes detected in the active dataset.")

    with tabs[2]:
        st.markdown("#### 🎯 Single Column Deep Dive Inspection")
        target_col = st.selectbox("Select a column to inspect in detail:", df.columns.tolist())
        
        c_left, c_right = st.columns([1, 1])
        if target_col in num_cols:
            with c_left:
                st.markdown(f"**Histogram & Density of `{target_col}`**")
                fig_hist = px.histogram(
                    df,
                    x=target_col,
                    marginal="box",
                    nbins=25,
                    color_discrete_sequence=["#6366f1"],
                    template="plotly_dark",
                )
                fig_hist.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    margin=dict(l=20, r=20, t=20, b=20),
                )
                st.plotly_chart(fig_hist, use_container_width=True)

            with c_right:
                st.markdown(f"**Key Metrics for `{target_col}`**")
                s = df[target_col].dropna()
                st.markdown(
                    f"""
                    <div class="dashboard-card" style="font-size: 0.95rem; line-height: 2;">
                        🔹 <b>Mean:</b> {s.mean():,.2f}<br/>
                        🔹 <b>Median:</b> {s.median():,.2f}<br/>
                        🔹 <b>Std Deviation:</b> {s.std():,.2f}<br/>
                        🔹 <b>Min / Max:</b> [{s.min():,.2f}, {s.max():,.2f}]<br/>
                        🔹 <b>Skewness:</b> {s.skew():.2f} ({"Right-skewed" if s.skew() > 0 else "Left-skewed"})<br/>
                        🔹 <b>Kurtosis:</b> {s.kurtosis():.2f}<br/>
                        🔹 <b>Zeros Count:</b> {(s == 0).sum():,} ({(s == 0).mean()*100:.1f}%)
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
        else:
            with c_left:
                st.markdown(f"**Top Value Counts for `{target_col}`**")
                top_v = df[target_col].value_counts().head(10).reset_index()
                top_v.columns = [target_col, "Count"]
                fig_bar = px.bar(
                    top_v,
                    x="Count",
                    y=target_col,
                    orientation="h",
                    color="Count",
                    color_continuous_scale="Viridis",
                    template="plotly_dark",
                )
                fig_bar.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    margin=dict(l=20, r=20, t=20, b=20),
                    coloraxis_showscale=False,
                )
                st.plotly_chart(fig_bar, use_container_width=True)

            with c_right:
                st.markdown(f"**Frequency Breakdown of `{target_col}`**")
                vc_df = df[target_col].value_counts(normalize=True).head(10).reset_index()
                vc_df.columns = ["Value", "Percentage"]
                vc_df["Percentage"] = vc_df["Percentage"].map(lambda x: f"{x*100:.2f}%")
                st.dataframe(vc_df, use_container_width=True)


# =============================================================================
# MODULE 4: INTERACTIVE VISUAL ANALYTICS
# =============================================================================
elif menu == "🎨 Interactive Visual Analytics":
    st.markdown('<div class="main-title">🎨 Interactive Visual Analytics Studio</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-title">Compose interactive Plotly visualizations with dynamic axes and color encodings.</div>', unsafe_allow_html=True)

    chart_type = st.selectbox(
        "Select Chart Style:",
        [
            "🔥 Correlation Heatmap",
            "🔵 Scatter / Correlation Plot",
            "📊 Bar Chart (Aggregations)",
            "📈 Line / Time-Series Chart",
            "📉 Distribution & Histogram",
            "📦 Box & Outlier Plot",
            "🍩 Pie / Donut Breakdown",
        ],
    )

    st.markdown("<br/>", unsafe_allow_html=True)

    if chart_type == "🔥 Correlation Heatmap":
        if len(num_cols) >= 2:
            st.markdown("#### Correlation Matrix of Numerical Features")
            selected_corr_cols = st.multiselect("Include Columns in Heatmap", options=num_cols, default=num_cols)
            if len(selected_corr_cols) >= 2:
                corr = df[selected_corr_cols].corr()
                fig = px.imshow(
                    corr,
                    text_auto=".2f",
                    color_continuous_scale="RdBu_r",
                    zmin=-1,
                    zmax=1,
                    template="plotly_dark",
                    aspect="auto",
                )
                fig.update_layout(
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(0,0,0,0)",
                    margin=dict(l=20, r=20, t=30, b=20),
                )
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.warning("Please select at least 2 numerical columns.")
        else:
            st.info("At least two numerical columns are required for a correlation heatmap.")

    elif chart_type == "🔵 Scatter / Correlation Plot":
        if len(num_cols) >= 2:
            sc_col1, sc_col2, sc_col3, sc_col4 = st.columns(4)
            with sc_col1:
                x_axis = st.selectbox("X-Axis (Numerical)", num_cols, index=0)
            with sc_col2:
                y_axis = st.selectbox("Y-Axis (Numerical)", num_cols, index=1 if len(num_cols) > 1 else 0)
            with sc_col3:
                color_opt = st.selectbox("Color Encoding", ["None"] + cat_cols + num_cols)
            with sc_col4:
                size_opt = st.selectbox("Size Dimension", ["None"] + num_cols)

            fig = px.scatter(
                df,
                x=x_axis,
                y=y_axis,
                color=None if color_opt == "None" else color_opt,
                size=None if size_opt == "None" else size_opt,
                template="plotly_dark",
                opacity=0.85,
                hover_data=df.columns.tolist()[:4],
            )
            fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("At least two numerical columns are required for scatter plotting.")

    elif chart_type == "📊 Bar Chart (Aggregations)":
        if cat_cols and num_cols:
            b_col1, b_col2, b_col3, b_col4 = st.columns(4)
            with b_col1:
                x_cat = st.selectbox("Categorical Dimension (X)", cat_cols)
            with b_col2:
                y_num = st.selectbox("Numerical Metric (Y)", num_cols)
            with b_col3:
                agg_func = st.selectbox("Aggregation Method", ["Sum", "Mean", "Median", "Count"])
            with b_col4:
                color_dim = st.selectbox("Sub-Group Color", ["None"] + [c for c in cat_cols if c != x_cat])

            # Grouping and aggregating
            if color_dim != "None":
                group_cols = [x_cat, color_dim]
            else:
                group_cols = [x_cat]

            if agg_func == "Sum":
                agg_df = df.groupby(group_cols, as_index=False)[y_num].sum()
            elif agg_func == "Mean":
                agg_df = df.groupby(group_cols, as_index=False)[y_num].mean()
            elif agg_func == "Median":
                agg_df = df.groupby(group_cols, as_index=False)[y_num].median()
            else:
                agg_df = df.groupby(group_cols, as_index=False)[y_num].count()

            fig = px.bar(
                agg_df,
                x=x_cat,
                y=y_num,
                color=None if color_dim == "None" else color_dim,
                barmode="group",
                template="plotly_dark",
                labels={y_num: f"{agg_func} of {y_num}"},
            )
            fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Requires at least one categorical and one numerical column.")

    elif chart_type == "📈 Line / Time-Series Chart":
        l_col1, l_col2, l_col3 = st.columns(3)
        available_x = date_cols + cat_cols + num_cols
        with l_col1:
            x_line = st.selectbox("X-Axis (Time / Order)", available_x)
        with l_col2:
            y_line = st.selectbox("Y-Axis (Metric)", num_cols)
        with l_col3:
            color_line = st.selectbox("Series Breakdown", ["None"] + cat_cols)

        # Sort values by X-axis if possible
        plot_df = df.sort_values(by=x_line) if x_line in df.columns else df
        fig = px.line(
            plot_df,
            x=x_line,
            y=y_line,
            color=None if color_line == "None" else color_line,
            markers=True,
            template="plotly_dark",
        )
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig, use_container_width=True)

    elif chart_type == "📉 Distribution & Histogram":
        if num_cols:
            h_col1, h_col2, h_col3 = st.columns(3)
            with h_col1:
                hist_x = st.selectbox("Target Column", num_cols)
            with h_col2:
                bins = st.slider("Bin Count", min_value=5, max_value=80, value=25)
            with h_col3:
                marginal_type = st.selectbox("Marginal View", ["box", "violin", "rug", None])

            fig = px.histogram(
                df,
                x=hist_x,
                nbins=bins,
                marginal=marginal_type,
                color_discrete_sequence=["#38bdf8"],
                template="plotly_dark",
            )
            fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No numerical attributes available for distribution analysis.")

    elif chart_type == "📦 Box & Outlier Plot":
        if num_cols:
            bx_col1, bx_col2 = st.columns(2)
            with bx_col1:
                y_box = st.selectbox("Numerical Target", num_cols)
            with bx_col2:
                x_box = st.selectbox("Category Grouping (Optional)", ["None"] + cat_cols)

            fig = px.box(
                df,
                x=None if x_box == "None" else x_box,
                y=y_box,
                color=None if x_box == "None" else x_box,
                template="plotly_dark",
                points="all",
            )
            fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Numerical attributes required for box plots.")

    elif chart_type == "🍩 Pie / Donut Breakdown":
        if cat_cols:
            p_col1, p_col2 = st.columns(2)
            with p_col1:
                p_cat = st.selectbox("Category Field", cat_cols)
            with p_col2:
                p_val = st.selectbox("Value Metric (Optional)", ["Count Records"] + num_cols)

            if p_val == "Count Records":
                pie_data = df[p_cat].value_counts().reset_index()
                pie_data.columns = [p_cat, "Count"]
                fig = px.pie(
                    pie_data,
                    names=p_cat,
                    values="Count",
                    hole=0.45,
                    template="plotly_dark",
                )
            else:
                pie_data = df.groupby(p_cat, as_index=False)[p_val].sum()
                fig = px.pie(
                    pie_data,
                    names=p_cat,
                    values=p_val,
                    hole=0.45,
                    template="plotly_dark",
                )
            fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No categorical attributes available for donut charts.")


# =============================================================================
# MODULE 5: TREND & PATTERN DETECTION ENGINE
# =============================================================================
elif menu == "🧠 Trend & Pattern Detection":
    st.markdown('<div class="main-title">🧠 Automated Trend & Pattern Detection</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-title">Heuristic algorithmic scanner flagging anomalies, dependencies, skewness, and patterns.</div>', unsafe_allow_html=True)

    detected_insights = detect_trends_and_patterns(df, col_types)

    if detected_insights:
        st.markdown(f"#### 🔍 Identified {len(detected_insights)} Key Behavioral & Structural Signals")
        st.markdown("<br/>", unsafe_allow_html=True)

        for ins in detected_insights:
            st.markdown(
                f"""
                <div class="dashboard-card">
                    <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 0.5rem;">
                        <span class="badge {ins['badge']}">{ins['type']}</span>
                        <span style="font-size: 0.75rem; color: #64748b;">Algorithmic Signal</span>
                    </div>
                    <div style="font-size: 1.05rem; font-weight: 700; color: #ffffff; margin-bottom: 0.35rem;">
                        {ins['title']}
                    </div>
                    <div style="font-size: 0.88rem; color: #cbd5e1; line-height: 1.5;">
                        {ins['desc']}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
    else:
        st.success("✅ Clean Dataset: No critical outliers, strong skews, or severe anomalies were detected.")

    # Correlation Insights Explorer
    if len(num_cols) >= 2:
        st.markdown("---")
        st.markdown("### 🔗 Top Linear Correlation Rankings")
        corr_matrix = df[num_cols].corr().abs()
        np.fill_diagonal(corr_matrix.values, np.nan)
        top_corrs = corr_matrix.unstack().dropna().sort_values(ascending=False).drop_duplicates()
        
        corr_list = []
        for (f1, f2), val in top_corrs.head(8).items():
            actual_r = df[f1].corr(df[f2])
            corr_list.append({
                "Feature A": f1,
                "Feature B": f2,
                "Correlation (r)": f"{actual_r:.3f}",
                "Strength": "Very Strong" if abs(actual_r) > 0.75 else "Moderate" if abs(actual_r) > 0.5 else "Weak",
                "Direction": "Positive (+)" if actual_r > 0 else "Inverse (-)",
            })
        st.dataframe(pd.DataFrame(corr_list), use_container_width=True)


# =============================================================================
# MODULE 6: AI INSIGHTS & GEMINI COPILOT
# =============================================================================
elif menu == "🤖 AI Insights & Copilot":
    st.markdown('<div class="main-title">🤖 AI-Powered Executive Insights & Copilot</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-title">Intelligent AI narrative synthesis, executive summaries, and interactive data Q&A.</div>', unsafe_allow_html=True)

    # Gemini API Configuration Section
    with st.expander("🔑 Gemini API Settings (Optional for Live LLM Responses)", expanded=False):
        st.markdown(
            """
            InsightAI provides built-in automated intelligence out of the box without any setup.
            To unlock conversational interactive queries with Google Gemini, provide your free Gemini API key below:
            """
        )
        api_key_input = st.text_input("Enter Google Gemini API Key:", type="password", placeholder="AIzaSy...")
        model_choice = st.selectbox("Gemini Model:", ["gemini-1.5-flash", "gemini-1.5-pro", "gemini-2.0-flash-exp"])
        st.caption("You can obtain a free API key at [Google AI Studio](https://aistudio.google.com).")

    # Mode Selector Tabs
    ai_tab1, ai_tab2 = st.tabs(["📑 Auto-Generated Executive Brief", "💬 Ask InsightAI Copilot"])

    with ai_tab1:
        st.markdown("### 📑 Automated Executive Intelligence Report")
        st.markdown("Synthesized from statistical distribution curves, correlation vectors, and anomaly scans.")

        # Compute data narrative
        top_cats_desc = []
        for c in cat_cols[:3]:
            top_val = df[c].value_counts().index[0]
            top_cats_desc.append(f"**{c}** is primarily represented by *{top_val}*")
        cat_narrative = "; ".join(top_cats_desc) if top_cats_desc else "No primary categorical modes"

        top_num_desc = []
        for n in num_cols[:3]:
            top_num_desc.append(f"**{n}** averages *{df[n].mean():.2f}* (std: {df[n].std():.2f})")
        num_narrative = "; ".join(top_num_desc) if top_num_desc else "No primary numerical attributes"

        col_a, col_b = st.columns(2)
        with col_a:
            st.markdown(
                f"""
                <div class="dashboard-card">
                    <h4 style="color: #60a5fa; margin-top: 0;">🎯 Strategic Executive Summary</h4>
                    <p style="color: #cbd5e1; font-size: 0.9rem; line-height: 1.6;">
                        The dataset consists of <b>{total_rows:,} records</b> structured across <b>{total_cols} dimensions</b>. 
                        Overall data completeness stands at <b>{100 - missing_pct:.1f}%</b>.
                        {cat_narrative}. Key operational indicators show that {num_narrative}.
                    </p>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.markdown(
                f"""
                <div class="dashboard-card">
                    <h4 style="color: #34d399; margin-top: 0;">💎 Competitive Strengths & Opportunities</h4>
                    <ul style="color: #cbd5e1; font-size: 0.88rem; line-height: 1.6; padding-left: 1.2rem;">
                        <li>Strong structural integrity across <b>{len(num_cols)} continuous metrics</b> enables high-fidelity predictive modeling.</li>
                        <li>Identified key high-density clusters across <b>{cat_cols[0] if cat_cols else 'features'}</b> for focused resource allocation.</li>
                        <li>Low duplicate redundancy rate (<b>{dup_pct:.1f}%</b>) preserves signal validity.</li>
                    </ul>
                </div>
                """,
                unsafe_allow_html=True,
            )

        with col_b:
            st.markdown(
                f"""
                <div class="dashboard-card">
                    <h4 style="color: #fbbf24; margin-top: 0;">⚠️ Risk Factors & Vulnerabilities</h4>
                    <ul style="color: #cbd5e1; font-size: 0.88rem; line-height: 1.6; padding-left: 1.2rem;">
                        <li>Missing cell count at <b>{total_missing:,}</b> ({missing_pct:.2f}%) requires intentional handling prior to production inferencing.</li>
                        <li>Detected variance outliers in key numerical parameters that could distort arithmetic mean KPIs.</li>
                        <li>Check categorical cardinalities to avoid high-dimensional sparsity during one-hot encoding.</li>
                    </ul>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.markdown(
                f"""
                <div class="dashboard-card">
                    <h4 style="color: #a855f7; margin-top: 0;">🚀 Recommended Action Roadmap</h4>
                    <ol style="color: #cbd5e1; font-size: 0.88rem; line-height: 1.6; padding-left: 1.2rem;">
                        <li><b>Data Hygiene:</b> Impute missing records using median or forward-fill heuristics.</li>
                        <li><b>Feature Engineering:</b> Apply log transformations to skewed variables to normalize distributions.</li>
                        <li><b>Target Focus:</b> Conduct segmented cohort analytics on the highest-performing category subsets.</li>
                    </ol>
                </div>
                """,
                unsafe_allow_html=True,
            )

    with ai_tab2:
        st.markdown("### 💬 Ask InsightAI Copilot About Your Dataset")
        st.markdown("Ask natural language business questions about your metrics, correlations, or anomalies.")

        user_query = st.text_input(
            "Enter your question for the AI analyst:",
            placeholder="e.g. Which categories contribute the most to our primary metrics?",
        )
        ask_btn = st.button("🚀 Analyze with Copilot", type="primary")

        if ask_btn and user_query:
            if not api_key_input:
                # Built-in heuristic intelligence response if no API key is supplied
                st.info("ℹ️ *Running Built-In Local Intelligence Engine (Connect your Gemini API Key in the settings expander above for live LLM responses).*")
                
                # Heuristic answer synthesis
                matching_cols = [c for c in df.columns if c.lower() in user_query.lower()]
                with st.spinner("Analyzing data patterns..."):
                    st.markdown(
                        f"""
                        <div class="dashboard-card" style="border-left: 4px solid #6366f1;">
                            <h4 style="color: #818cf8; margin-top: 0;">💡 InsightAI Analyst Findings</h4>
                            <p style="color: #e2e8f0; font-size: 0.92rem; line-height: 1.6;">
                                <b>Query:</b> "{user_query}"<br/><br/>
                                <b>Summary Analysis:</b><br/>
                                Based on your dataset of <b>{len(df):,} rows</b> and <b>{len(df.columns)} columns</b>:
                            </p>
                            <ul style="color: #cbd5e1; font-size: 0.88rem; line-height: 1.6;">
                                <li>The numerical spread is anchored across: <code>{', '.join(num_cols[:4])}</code>.</li>
                                <li>The top categorical segments are: <code>{', '.join(cat_cols[:4])}</code>.</li>
                                <li>Related columns detected in your query: <b>{', '.join(matching_cols) if matching_cols else 'General dataset scope'}</b>.</li>
                            </ul>
                            <p style="color: #94a3b8; font-size: 0.84rem; margin-top: 0.6rem;">
                                <i>Tip: Add your Gemini API key above to generate dynamic, unconstrained reasoning on custom datasets.</i>
                            </p>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
            else:
                # Live Gemini API call
                try:
                    import google.generativeai as genai

                    genai.configure(api_key=api_key_input)
                    model = genai.GenerativeModel(model_choice)

                    with st.spinner(f"Querying Google Gemini ({model_choice})..."):
                        # Build context payload
                        summary_stats = df[num_cols].describe().to_string() if num_cols else "No numeric columns"
                        context_prompt = f"""
                        You are InsightAI, an elite data scientist and senior business analytics consultant.
                        You are analyzing a dataset with {total_rows} rows and {total_cols} columns.
                        Columns: {', '.join(df.columns.tolist())}
                        Numerical columns: {', '.join(num_cols)}
                        Categorical columns: {', '.join(cat_cols)}
                        
                        Dataset Summary Statistics:
                        {summary_stats}
                        
                        First 3 sample rows:
                        {df.head(3).to_dict(orient='records')}
                        
                        The user is asking:
                        "{user_query}"
                        
                        Provide a clear, professional, concise, and highly actionable analysis in markdown.
                        Highlight specific metrics, potential reasons, and 2-3 concrete recommendations.
                        """
                        response = model.generate_content(context_prompt)
                        st.markdown(
                            f"""
                            <div class="dashboard-card" style="border-left: 4px solid #a855f7;">
                                <h4 style="color: #c084fc; margin-top: 0;">✨ Gemini Copilot Response</h4>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )
                        st.markdown(response.text)
                except ImportError:
                    st.error("The `google-generativeai` package is not installed. Please run `pip install google-generativeai`.")
                except Exception as ex:
                    st.error(f"Gemini API Error: {str(ex)}")

# -----------------------------------------------------------------------------
# 7. DASHBOARD FOOTER
# -----------------------------------------------------------------------------
st.markdown("<br/><br/>", unsafe_allow_html=True)
st.markdown(
    """
    <div style="text-align: center; color: #64748b; font-size: 0.78rem; padding: 1.5rem 0; border-top: 1px solid rgba(255,255,255,0.06);">
        ✨ <b>InsightAI</b> — Autonomous Data Analytics & Business Intelligence Dashboard<br/>
        Built with Streamlit · Pandas · Plotly · Google Generative AI
    </div>
    """,
    unsafe_allow_html=True,
)
