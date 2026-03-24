# Statify MVP — Implementation Plan

Statify is a **Python + Streamlit** application that allows non-technical users to upload a CSV, instantly get auto-detected variable types, descriptive statistics, and beautiful Matplotlib/Seaborn charts — all in a clean, premium web UI.

---

## Proposed Changes

### Project Root — `d:\APPS\analitic`

```
analitic/
├── app.py                    # Streamlit main entry point
├── requirements.txt          # All dependencies
├── config.py                 # App settings & theme config
├── assets/
│   └── style.css             # Custom premium CSS
└── utils/
    ├── __init__.py
    ├── data_loader.py        # CSV upload & Pandas parsing
    ├── type_detector.py      # Auto quantitative/qualitative detection
    ├── statistics.py         # Descriptive stats computation
    ├── visualizations.py     # Chart generation (hist, bar, pie, boxplot)
    └── exporter.py           # Export stats to JSON, save charts as PNG
```

---

### Core Modules

#### [NEW] `requirements.txt`
- `streamlit`, `pandas`, `numpy`, `matplotlib`, `seaborn`

#### [NEW] `config.py`
- App name, version, default theme colors, chart style

#### [NEW] `utils/data_loader.py`
- `load_csv(file)` → returns `pd.DataFrame`
- Handles encoding detection and basic cleaning (strip whitespace, drop all-null cols)

#### [NEW] `utils/type_detector.py`
- `detect_types(df)` → returns `{"quantitative": [...], "qualitative": [...]}`
- Logic: numeric dtypes → quantitative; object/bool/low-cardinality int → qualitative

#### [NEW] `utils/statistics.py`
- `quantitative_stats(series)` → dict with mean, median, std, min, max, range, Q1, Q3, IQR
- `qualitative_stats(series)` → dict with value counts, percentages, mode

#### [NEW] `utils/visualizations.py`
- `plot_histogram(series, title)` → Matplotlib figure
- `plot_boxplot(series, title)` → Matplotlib figure
- `plot_bar(series, title)` → Seaborn figure
- `plot_pie(series, title)` → Matplotlib figure
- All return `matplotlib.figure.Figure` for Streamlit rendering

#### [NEW] `utils/exporter.py`
- `export_stats_json(stats_dict)` → JSON bytes for download
- `export_chart_png(fig)` → PNG bytes for download

#### [NEW] `assets/style.css`
- Premium dark-mode gradient UI with custom sidebar, cards, buttons

#### [NEW] `app.py`
Five sections via Streamlit sidebar navigation:

| Section | Content |
|---|---|
| 🏠 **Home** | Hero, upload widget, quick instructions |
| 📋 **Preview** | `st.dataframe` with shape info, dtypes, detected variable types |
| 📊 **Analysis** | Variable selector → stats table + chart tabs |
| 📁 **Export** | Download JSON stats, download charts as PNG |
| ℹ️ **About** | App info, tech stack |

---

## Verification Plan

### Automated / CLI Checks
```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the app
streamlit run app.py
```

### Browser Testing (via browser subagent)
1. Upload a sample CSV (will use Titanic/Iris dataset)
2. Verify dataset preview shows correct rows/columns
3. Select a quantitative variable → verify stats table (mean, median, std…) and histogram render
4. Select a qualitative variable → verify frequency table (count, %) and bar/pie charts render
5. Export JSON → verify downloadable file is valid JSON
6. Verify the UI looks premium (dark theme, cards, charts)

### Test CSV
A small test CSV (`test_data.csv`) will be generated programmatically with both numeric and categorical columns.
