"""
statistics.py — Descriptive statistics computation.
"""
import pandas as pd
import numpy as np


def quantitative_stats(series: pd.Series) -> dict:
    """Full descriptive stats for a numeric variable."""
    s = series.dropna()
    if len(s) == 0:
        return {}

    q1 = float(np.percentile(s, 25))
    q3 = float(np.percentile(s, 75))

    return {
        "Count": int(s.count()),
        "Missing": int(series.isnull().sum()),
        "Mean": round(float(s.mean()), 4),
        "Median": round(float(s.median()), 4),
        "Std Dev": round(float(s.std()), 4),
        "Variance": round(float(s.var()), 4),
        "Min": round(float(s.min()), 4),
        "Max": round(float(s.max()), 4),
        "Range": round(float(s.max() - s.min()), 4),
        "Q1 (25%)": round(q1, 4),
        "Q3 (75%)": round(q3, 4),
        "IQR": round(q3 - q1, 4),
        "Skewness": round(float(s.skew()), 4),
        "Kurtosis": round(float(s.kurtosis()), 4),
    }


def qualitative_stats(series: pd.Series) -> pd.DataFrame:
    """Frequency table for a categorical variable."""
    s = series.dropna().astype(str)
    counts = s.value_counts()
    pct = (counts / counts.sum() * 100).round(2)

    df = pd.DataFrame({
        "Category": counts.index,
        "Count": counts.values,
        "Percentage (%)": pct.values,
    })
    df = df.reset_index(drop=True)
    return df


def qualitative_summary(series: pd.Series) -> dict:
    """Quick summary metrics for a qualitative variable."""
    s = series.dropna().astype(str)
    counts = s.value_counts()
    return {
        "Count": int(s.count()),
        "Missing": int(series.isnull().sum()),
        "Unique Values": int(s.nunique()),
        "Mode": str(counts.index[0]) if len(counts) > 0 else "N/A",
        "Mode Frequency": int(counts.iloc[0]) if len(counts) > 0 else 0,
        "Mode %": round(counts.iloc[0] / s.count() * 100, 2) if len(counts) > 0 else 0,
    }
