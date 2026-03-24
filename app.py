"""
app.py — Statify: Main Streamlit application.
"""

import sys
import os

# Ensure project root is on Python path so utils can be imported
sys.path.insert(0, os.path.dirname(__file__))

import streamlit as st
import pandas as pd

from config import (
    APP_NAME, APP_VERSION, APP_TAGLINE,
    MAX_PREVIEW_ROWS, MAX_PIE_CATEGORIES
)
from utils.data_loader import load_csv, get_summary
from utils.type_detector import detect_types, type_label
from utils.statistics import quantitative_stats, qualitative_stats, qualitative_summary
from utils.visualizations import plot_histogram, plot_boxplot, plot_bar, plot_pie
from utils.exporter import export_stats_json, export_chart_png, export_full_report_json

# ── Page config ───────────────────────────────────────────────────────────────

st.set_page_config(
    page_title=APP_NAME,
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────

st.markdown("""
<style>
/* ─── Base ─────────────────────────────────────────── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
    background-color: #0F1117;
    color: #E8EAF0;
}

/* ─── Sidebar ───────────────────────────────────────── */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #13151F 0%, #0D0F18 100%);
    border-right: 1px solid #1E2130;
}

section[data-testid="stSidebar"] .block-container {
    padding-top: 1.5rem;
}

/* ─── Header / Hero ─────────────────────────────────── */
.statify-hero {
    background: linear-gradient(135deg, #1a1d2e 0%, #12141e 100%);
    border: 1px solid #2A2D3E;
    border-radius: 16px;
    padding: 2rem 2.5rem;
    margin-bottom: 1.8rem;
    position: relative;
    overflow: hidden;
}
.statify-hero::before {
    content: "";
    position: absolute;
    top: -60px; right: -60px;
    width: 220px; height: 220px;
    background: radial-gradient(circle, rgba(108,99,255,0.18) 0%, transparent 70%);
    border-radius: 50%;
}
.statify-hero::after {
    content: "";
    position: absolute;
    bottom: -40px; left: -40px;
    width: 160px; height: 160px;
    background: radial-gradient(circle, rgba(255,101,132,0.12) 0%, transparent 70%);
    border-radius: 50%;
}
.hero-title {
    font-size: 2.4rem;
    font-weight: 800;
    background: linear-gradient(90deg, #6C63FF, #FF6584);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin: 0 0 0.3rem 0;
    line-height: 1.2;
}
.hero-sub {
    color: #8B90A8;
    font-size: 1rem;
    font-weight: 400;
    margin: 0;
}
.hero-badge {
    display: inline-block;
    background: rgba(108,99,255,0.15);
    border: 1px solid rgba(108,99,255,0.35);
    color: #9B94FF;
    border-radius: 20px;
    padding: 2px 12px;
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.05em;
    margin-bottom: 0.8rem;
}

/* ─── Metric Cards ──────────────────────────────────── */
.metric-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(140px, 1fr));
    gap: 0.8rem;
    margin: 1rem 0;
}
.metric-card {
    background: #13151F;
    border: 1px solid #1E2130;
    border-radius: 12px;
    padding: 1rem 1.2rem;
    text-align: center;
    transition: border-color 0.25s, transform 0.2s;
}
.metric-card:hover {
    border-color: #6C63FF;
    transform: translateY(-2px);
}
.metric-value {
    font-size: 1.6rem;
    font-weight: 700;
    color: #6C63FF;
    display: block;
}
.metric-label {
    font-size: 0.72rem;
    color: #8B90A8;
    text-transform: uppercase;
    letter-spacing: 0.07em;
    margin-top: 2px;
}

/* ─── Section Headers ───────────────────────────────── */
.section-title {
    color: #E8EAF0;
    font-size: 1.25rem;
    font-weight: 700;
    margin: 1.5rem 0 0.8rem 0;
    padding-bottom: 0.4rem;
    border-bottom: 2px solid;
    border-image: linear-gradient(90deg, #6C63FF, transparent) 1;
}

/* ─── Variable Chips ────────────────────────────────── */
.chip-quant {
    display: inline-block;
    background: rgba(108,99,255,0.15);
    border: 1px solid rgba(108,99,255,0.35);
    color: #9B94FF;
    border-radius: 20px;
    padding: 3px 14px;
    font-size: 0.78rem;
    font-weight: 600;
    margin: 3px 4px;
}
.chip-qual {
    display: inline-block;
    background: rgba(255,101,132,0.12);
    border: 1px solid rgba(255,101,132,0.3);
    color: #FF8FA3;
    border-radius: 20px;
    padding: 3px 14px;
    font-size: 0.78rem;
    font-weight: 600;
    margin: 3px 4px;
}

/* ─── Stat Table ────────────────────────────────────── */
.stat-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 0.88rem;
}
.stat-table th {
    background: #1A1D2E;
    color: #9B94FF;
    padding: 8px 14px;
    text-align: left;
    font-weight: 600;
    border-bottom: 1px solid #2A2D3E;
}
.stat-table td {
    padding: 7px 14px;
    border-bottom: 1px solid #1A1D2E;
    color: #C9CBD8;
}
.stat-table tr:hover td {
    background: #14172A;
}

/* ─── Upload zone ───────────────────────────────────── */
[data-testid="stFileUploader"] {
    border: 2px dashed #2A2D3E !important;
    border-radius: 12px !important;
    padding: 1rem !important;
    transition: border-color 0.3s;
}
[data-testid="stFileUploader"]:hover {
    border-color: #6C63FF !important;
}

/* ─── Buttons ───────────────────────────────────────── */
.stButton > button {
    background: linear-gradient(135deg, #6C63FF, #FF6584) !important;
    color: white !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    padding: 0.55rem 1.6rem !important;
    transition: opacity 0.2s, transform 0.15s !important;
}
.stButton > button:hover {
    opacity: 0.88 !important;
    transform: translateY(-1px) !important;
}

/* ─── Sidebar labels ────────────────────────────────── */
.sidebar-label {
    color: #8B90A8;
    font-size: 0.72rem;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    font-weight: 600;
    margin: 1.2rem 0 0.4rem 0;
}
</style>
""", unsafe_allow_html=True)


# ── Helpers ───────────────────────────────────────────────────────────────────

def render_hero():
    st.markdown("""
    <div class="statify-hero">
        <div class="hero-badge">📊 MVP v{version}</div>
        <h1 class="hero-title">{name}</h1>
        <p class="hero-sub">{tagline}</p>
    </div>
    """.format(name=APP_NAME, version=APP_VERSION, tagline=APP_TAGLINE),
    unsafe_allow_html=True)


def render_dataset_summary(summary: dict):
    miss_color = "#FF6584" if summary["missing_pct"] > 5 else "#6C63FF"
    dup_color  = "#FF6584" if summary["duplicate_rows"] > 0 else "#6C63FF"
    st.markdown(f"""
    <div class="metric-grid">
        <div class="metric-card">
            <span class="metric-value" style="color:#6C63FF">{summary['rows']:,}</span>
            <span class="metric-label">Rows</span>
        </div>
        <div class="metric-card">
            <span class="metric-value" style="color:#6C63FF">{summary['columns']}</span>
            <span class="metric-label">Columns</span>
        </div>
        <div class="metric-card">
            <span class="metric-value" style="color:{miss_color}">{summary['missing_cells']:,}</span>
            <span class="metric-label">Missing Cells</span>
        </div>
        <div class="metric-card">
            <span class="metric-value" style="color:{miss_color}">{summary['missing_pct']}%</span>
            <span class="metric-label">Missing %</span>
        </div>
        <div class="metric-card">
            <span class="metric-value" style="color:{dup_color}">{summary['duplicate_rows']}</span>
            <span class="metric-label">Duplicate Rows</span>
        </div>
    </div>""", unsafe_allow_html=True)


def render_stat_table(stats: dict):
    rows = "".join(
        f"<tr><td><b>{k}</b></td><td>{v}</td></tr>"
        for k, v in stats.items()
    )
    st.markdown(f"""
    <table class="stat-table">
        <thead><tr><th>Statistic</th><th>Value</th></tr></thead>
        <tbody>{rows}</tbody>
    </table>""", unsafe_allow_html=True)


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    # ── Session state init ────────────────────────────────────────────────────
    if "df" not in st.session_state:
        st.session_state.df = None
    if "types" not in st.session_state:
        st.session_state.types = None
    if "page" not in st.session_state:
        st.session_state.page = "Upload"

    # ── Sidebar ───────────────────────────────────────────────────────────────
    with st.sidebar:
        st.markdown(
            f"<h2 style='color:#6C63FF;font-weight:800;font-size:1.4rem;margin:0'>📊 {APP_NAME}</h2>",
            unsafe_allow_html=True
        )
        st.markdown(f"<p style='color:#8B90A8;font-size:0.78rem;margin-top:2px'>v{APP_VERSION}</p>",
                    unsafe_allow_html=True)
        st.divider()

        st.markdown("<div class='sidebar-label'>Navigation</div>", unsafe_allow_html=True)
        pages = ["Upload", "Preview", "Analysis", "Export"]
        icons = ["📂", "🔍", "📈", "💾"]
        for icon, pg in zip(icons, pages):
            active = "color:#6C63FF;font-weight:700;" if st.session_state.page == pg else "color:#C9CBD8;"
            if st.button(f"{icon}  {pg}", key=f"nav_{pg}", use_container_width=True):
                st.session_state.page = pg

        if st.session_state.df is not None:
            st.divider()
            st.markdown("<div class='sidebar-label'>Dataset</div>", unsafe_allow_html=True)
            df = st.session_state.df
            types = st.session_state.types
            n_q = len(types["quantitative"]) if types else 0
            n_cat = len(types["qualitative"]) if types else 0
            st.markdown(f"""
            <div style="font-size:0.82rem; color:#8B90A8; line-height:2">
                📋 <b style="color:#C9CBD8">{df.shape[0]:,}</b> rows × <b style="color:#C9CBD8">{df.shape[1]}</b> cols<br>
                🔢 <b style="color:#9B94FF">{n_q}</b> quantitative<br>
                🏷️ <b style="color:#FF8FA3">{n_cat}</b> qualitative
            </div>""", unsafe_allow_html=True)

    # ── Page Router ───────────────────────────────────────────────────────────
    page = st.session_state.page

    # ────────────────────────────────────── UPLOAD ────────────────────────────
    if page == "Upload":
        render_hero()

        col_l, col_r = st.columns([2, 1], gap="large")

        with col_l:
            st.markdown("<div class='section-title'>Upload Your Dataset</div>", unsafe_allow_html=True)
            uploaded = st.file_uploader(
                "Drop a CSV file here, or click to browse",
                type=["csv"],
                label_visibility="collapsed",
            )

            if uploaded:
                with st.spinner("Parsing dataset…"):
                    try:
                        df = load_csv(uploaded)
                        st.session_state.df = df
                        st.session_state.types = detect_types(df)
                        st.success(f"✅ **{uploaded.name}** loaded — {df.shape[0]:,} rows × {df.shape[1]} columns")
                        if st.button("Go to Preview →"):
                            st.session_state.page = "Preview"
                            st.rerun()
                    except Exception as e:
                        st.error(f"❌ Failed to load file: {e}")

        with col_r:
            st.markdown("<div class='section-title'>How It Works</div>", unsafe_allow_html=True)
            st.markdown("""
            <div style="color:#8B90A8; font-size:0.88rem; line-height:1.9">
            1️⃣  <b style="color:#C9CBD8">Upload</b> a CSV file<br>
            2️⃣  <b style="color:#C9CBD8">Preview</b> your dataset<br>
            3️⃣  <b style="color:#C9CBD8">Analyse</b> variables instantly<br>
            4️⃣  <b style="color:#C9CBD8">Export</b> stats &amp; charts
            </div>""", unsafe_allow_html=True)

            st.markdown("<br>", unsafe_allow_html=True)
            st.info("💡 Supports CSV files up to several MB. Encoding is auto-detected (UTF-8 / Latin-1).")

    # ────────────────────────────────────── PREVIEW ───────────────────────────
    elif page == "Preview":
        if st.session_state.df is None:
            st.warning("No dataset loaded. Please upload a file first.")
            if st.button("← Go to Upload"):
                st.session_state.page = "Upload"
                st.rerun()
            return

        df    = st.session_state.df
        types = st.session_state.types

        st.markdown("<div class='section-title'>Dataset Preview</div>", unsafe_allow_html=True)
        render_dataset_summary(get_summary(df))

        # Variable type summary
        st.markdown("<div class='section-title'>Detected Variables</div>", unsafe_allow_html=True)
        col_q, col_c = st.columns(2)
        with col_q:
            st.markdown("**🔢 Quantitative**")
            if types["quantitative"]:
                chips = "".join(f"<span class='chip-quant'>{c}</span>" for c in types["quantitative"])
                st.markdown(chips, unsafe_allow_html=True)
            else:
                st.caption("None detected")
        with col_c:
            st.markdown("**🏷️ Qualitative**")
            if types["qualitative"]:
                chips = "".join(f"<span class='chip-qual'>{c}</span>" for c in types["qualitative"])
                st.markdown(chips, unsafe_allow_html=True)
            else:
                st.caption("None detected")

        # Data table
        st.markdown("<div class='section-title'>Data Table</div>", unsafe_allow_html=True)
        n_rows = st.slider("Rows to display", 5, min(MAX_PREVIEW_ROWS, len(df)), 20)
        st.dataframe(df.head(n_rows), use_container_width=True, height=380)

        if st.button("Proceed to Analysis →"):
            st.session_state.page = "Analysis"
            st.rerun()

    # ────────────────────────────────────── ANALYSIS ──────────────────────────
    elif page == "Analysis":
        if st.session_state.df is None:
            st.warning("No dataset loaded.")
            if st.button("← Go to Upload"):
                st.session_state.page = "Upload"
                st.rerun()
            return

        df    = st.session_state.df
        types = st.session_state.types
        all_cols = types["quantitative"] + types["qualitative"]

        if not all_cols:
            st.error("No analysable columns found in this dataset.")
            return

        # Sidebar variable picker
        with st.sidebar:
            st.divider()
            st.markdown("<div class='sidebar-label'>Variable</div>", unsafe_allow_html=True)
            selected = st.selectbox(
                "Choose variable", all_cols,
                format_func=lambda c: f"{'🔢' if c in types['quantitative'] else '🏷️'}  {c}",
                label_visibility="collapsed",
            )

        col_type = type_label(selected, types)
        badge_html = (
            "<span class='chip-quant'>Quantitative</span>"
            if col_type == "Quantitative"
            else "<span class='chip-qual'>Qualitative</span>"
        )
        st.markdown(
            f"<div class='section-title'>Analysis — {selected} &nbsp;{badge_html}</div>",
            unsafe_allow_html=True
        )

        series = df[selected]

        if col_type == "Quantitative":
            stats = quantitative_stats(series)

            left, right = st.columns([1, 1.5], gap="large")

            with left:
                st.markdown("**📋 Descriptive Statistics**")
                render_stat_table(stats)

            with right:
                chart_type = st.radio("Chart type", ["Histogram", "Boxplot"],
                                      horizontal=True, label_visibility="collapsed")
                with st.spinner("Generating chart…"):
                    if chart_type == "Histogram":
                        fig = plot_histogram(series, selected)
                    else:
                        fig = plot_boxplot(series, selected)
                st.pyplot(fig, use_container_width=True)

                png_bytes = export_chart_png(fig)
                st.download_button(
                    "⬇ Download Chart (PNG)",
                    data=png_bytes,
                    file_name=f"{selected}_{chart_type.lower()}.png",
                    mime="image/png",
                )

        else:  # Qualitative
            summary  = qualitative_summary(series)
            freq_df  = qualitative_stats(series)

            left, right = st.columns([1, 1.5], gap="large")

            with left:
                st.markdown("**📋 Summary**")
                render_stat_table(summary)
                st.markdown("<br>**📊 Frequency Table**", unsafe_allow_html=True)
                st.dataframe(freq_df, use_container_width=True, hide_index=True)

            with right:
                chart_type = st.radio("Chart type", ["Bar Chart", "Pie Chart"],
                                      horizontal=True, label_visibility="collapsed")
                with st.spinner("Generating chart…"):
                    if chart_type == "Bar Chart":
                        fig = plot_bar(series, selected)
                    else:
                        fig = plot_pie(series, selected)
                st.pyplot(fig, use_container_width=True)

                png_bytes = export_chart_png(fig)
                st.download_button(
                    "⬇ Download Chart (PNG)",
                    data=png_bytes,
                    file_name=f"{selected}_{chart_type.lower().replace(' ', '_')}.png",
                    mime="image/png",
                )

    # ────────────────────────────────────── EXPORT ────────────────────────────
    elif page == "Export":
        if st.session_state.df is None:
            st.warning("No dataset loaded.")
            if st.button("← Go to Upload"):
                st.session_state.page = "Upload"
                st.rerun()
            return

        df    = st.session_state.df
        types = st.session_state.types

        st.markdown("<div class='section-title'>Export Results</div>", unsafe_allow_html=True)
        st.markdown(
            "<p style='color:#8B90A8;font-size:0.9rem'>Download a full JSON report containing all computed statistics for every variable.</p>",
            unsafe_allow_html=True
        )

        with st.spinner("Compiling full report…"):
            report = {
                "dataset_summary": get_summary(df),
                "variables": {}
            }
            for col in types["quantitative"]:
                report["variables"][col] = {
                    "type": "quantitative",
                    "stats": quantitative_stats(df[col])
                }
            for col in types["qualitative"]:
                report["variables"][col] = {
                    "type": "qualitative",
                    "summary": qualitative_summary(df[col]),
                    "frequency_table": qualitative_stats(df[col]).to_dict(orient="records")
                }

        json_bytes = export_full_report_json(report)

        col1, col2 = st.columns([1, 2])
        with col1:
            st.download_button(
                "⬇ Download Full Report (JSON)",
                data=json_bytes,
                file_name="statify_report.json",
                mime="application/json",
                use_container_width=True,
            )

        with col2:
            st.markdown(f"""
            <div style="background:#13151F;border:1px solid #1E2130;border-radius:12px;padding:1rem 1.4rem;font-size:0.85rem;color:#8B90A8">
                📦 Report includes:<br>
                &nbsp;&nbsp;• Dataset summary (rows, columns, missing, duplicates)<br>
                &nbsp;&nbsp;• <b style="color:#9B94FF">{len(types['quantitative'])}</b> quantitative variables with full descriptive stats<br>
                &nbsp;&nbsp;• <b style="color:#FF8FA3">{len(types['qualitative'])}</b> qualitative variables with frequency tables
            </div>""", unsafe_allow_html=True)

        st.divider()
        st.markdown("<div class='section-title'>Per-Variable Export</div>", unsafe_allow_html=True)

        all_cols = types["quantitative"] + types["qualitative"]
        variable = st.selectbox("Select variable", all_cols,
                                format_func=lambda c: f"{'🔢' if c in types['quantitative'] else '🏷️'}  {c}")

        col_type = type_label(variable, types)
        if col_type == "Quantitative":
            stats_data = quantitative_stats(df[variable])
        else:
            stats_data = qualitative_stats(df[variable])

        json_single = export_stats_json(stats_data, variable)
        st.download_button(
            f"⬇ Download {variable} stats (JSON)",
            data=json_single,
            file_name=f"{variable}_stats.json",
            mime="application/json",
        )


if __name__ == "__main__":
    main()
