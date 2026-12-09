"""Utility helpers — time series parsing and file detection."""

import io
import json
import pandas as pd


def detect_file_type(filename: str) -> str:
    if not filename:
        return "unknown"
    ext = filename.rsplit(".", 1)[-1].lower()
    return ext if ext in ("csv", "json") else "unknown"


def parse_time_series(content: bytes, file_type: str) -> tuple[pd.DataFrame, str, list]:
    """
    Parse file content and identify time + value columns.

    Returns (dataframe, time_column, value_columns).
    """
    try:
        if file_type == "csv":
            df = pd.read_csv(io.BytesIO(content))
        elif file_type == "json":
            df = pd.read_json(io.BytesIO(content))
        else:
            raise ValueError(f"Unsupported file type: {file_type}")
    except Exception as e:
        raise ValueError(f"Failed to parse file: {str(e)}")

    df.columns = [col.strip().replace(" ", "_").replace("-", "_").lower() for col in df.columns]

    # Identify time column
    time_col = None
    time_hints = ["date", "time", "timestamp", "datetime", "period", "day", "month"]
    for col in df.columns:
        if any(hint in col.lower() for hint in time_hints):
            time_col = col
            break

    if not time_col and len(df.columns) > 0:
        # Try to parse first column as datetime
        try:
            pd.to_datetime(df.iloc[:, 0])
            time_col = df.columns[0]
        except Exception:
            time_col = df.columns[0]

    # Identify value columns (numeric, excluding time)
    value_cols = []
    for col in df.columns:
        if col == time_col:
            continue
        if pd.api.types.is_numeric_dtype(df[col]):
            value_cols.append(col)

    if not value_cols:
        # Try coercing
        for col in df.columns:
            if col == time_col:
                continue
            try:
                pd.to_numeric(df[col], errors="raise")
                value_cols.append(col)
            except Exception:
                pass

    if not value_cols:
        value_cols = [c for c in df.columns if c != time_col][:3]

    return df, time_col or df.columns[0], value_cols
