"""
exporter.py — Export stats to JSON and charts to PNG bytes.
"""
import json
import io
import matplotlib.pyplot as plt
import pandas as pd


def export_stats_json(stats: dict | pd.DataFrame, variable_name: str) -> bytes:
    """Serialize stats dict or DataFrame to indented JSON bytes."""
    if isinstance(stats, pd.DataFrame):
        data = stats.to_dict(orient="records")
    else:
        data = stats

    payload = {
        "variable": variable_name,
        "statistics": data,
    }
    return json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")


def export_chart_png(fig: plt.Figure) -> bytes:
    """Render a Matplotlib figure to PNG bytes."""
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150, bbox_inches="tight",
                facecolor=fig.get_facecolor())
    buf.seek(0)
    return buf.getvalue()


def export_full_report_json(report: dict) -> bytes:
    """
    Export a full analysis report dict to JSON bytes.
    report = {
        "dataset_summary": {...},
        "variables": {
            "col_name": {"type": "quantitative"|"qualitative", "stats": {...}},
            ...
        }
    }
    """
    return json.dumps(report, ensure_ascii=False, indent=2, default=str).encode("utf-8")
