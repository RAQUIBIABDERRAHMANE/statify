"""
data_loader.py — CSV loading and basic cleaning.
"""
import pandas as pd
import io


def load_csv(file) -> pd.DataFrame:
    """
    Load a CSV file from a Streamlit UploadedFile or a path.
    Returns a cleaned DataFrame.
    """
    try:
        df = pd.read_csv(file, encoding="utf-8")
    except UnicodeDecodeError:
        if hasattr(file, "seek"):
            file.seek(0)
        df = pd.read_csv(file, encoding="latin-1")

    # Basic cleaning
    df.columns = [str(c).strip() for c in df.columns]          # strip column names
    df = df.dropna(axis=1, how="all")                          # drop all-null columns
    df = df.reset_index(drop=True)
    return df


def get_summary(df: pd.DataFrame) -> dict:
    """Return a quick dataset summary."""
    return {
        "rows": df.shape[0],
        "columns": df.shape[1],
        "missing_cells": int(df.isnull().sum().sum()),
        "missing_pct": round(df.isnull().sum().sum() / df.size * 100, 2),
        "duplicate_rows": int(df.duplicated().sum()),
    }
