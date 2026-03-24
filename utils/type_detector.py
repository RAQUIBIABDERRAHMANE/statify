"""
type_detector.py — Automatic variable type classification.
"""
import pandas as pd

# If a numeric column has fewer than this many unique values, treat as qualitative
NUMERIC_CATEGORICAL_THRESHOLD = 10


def detect_types(df: pd.DataFrame) -> dict:
    """
    Returns:
        {
            "quantitative": [col_name, ...],
            "qualitative":  [col_name, ...]
        }
    """
    quantitative = []
    qualitative = []

    for col in df.columns:
        series = df[col].dropna()
        if len(series) == 0:
            continue

        if pd.api.types.is_bool_dtype(series):
            qualitative.append(col)
        elif pd.api.types.is_numeric_dtype(series):
            n_unique = series.nunique()
            # Numeric but very low cardinality → likely categorical (e.g., 0/1 codes)
            if n_unique <= NUMERIC_CATEGORICAL_THRESHOLD and n_unique < len(series) * 0.05:
                qualitative.append(col)
            else:
                quantitative.append(col)
        else:
            qualitative.append(col)

    return {"quantitative": quantitative, "qualitative": qualitative}


def type_label(col: str, types: dict) -> str:
    if col in types["quantitative"]:
        return "Quantitative"
    if col in types["qualitative"]:
        return "Qualitative"
    return "Unknown"
