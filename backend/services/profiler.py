"""Automated data profiler for time-series datasets."""

import pandas as pd
import numpy as np


class DataProfiler:
    """Generates statistical profiles for uploaded time-series data."""

    def profile(self, df: pd.DataFrame, time_col: str, value_cols: list) -> dict:
        """Generate a comprehensive profile of the dataset."""
        profile = {
            "row_count": len(df),
            "column_count": len(df.columns),
            "time_range": {},
            "columns": {},
        }

        # Time range
        if time_col in df.columns:
            try:
                ts = pd.to_datetime(df[time_col])
                profile["time_range"] = {
                    "start": str(ts.min()),
                    "end": str(ts.max()),
                    "duration_days": (ts.max() - ts.min()).days,
                    "frequency": self._infer_frequency(ts),
                }
            except Exception:
                pass

        # Column stats
        for col in value_cols:
            if col in df.columns:
                series = pd.to_numeric(df[col], errors="coerce").dropna()
                if len(series) == 0:
                    continue
                profile["columns"][col] = {
                    "mean": round(float(series.mean()), 4),
                    "median": round(float(series.median()), 4),
                    "std": round(float(series.std()), 4),
                    "min": round(float(series.min()), 4),
                    "max": round(float(series.max()), 4),
                    "q25": round(float(series.quantile(0.25)), 4),
                    "q75": round(float(series.quantile(0.75)), 4),
                    "skewness": round(float(series.skew()), 4),
                    "null_count": int(df[col].isna().sum()),
                    "null_pct": round(float(df[col].isna().sum() / len(df) * 100), 2),
                }

        return profile

    @staticmethod
    def _infer_frequency(ts: pd.Series) -> str:
        """Infer the time-series frequency from timestamps."""
        if len(ts) < 2:
            return "unknown"
        diffs = ts.diff().dropna()
        median_diff = diffs.median()
        seconds = median_diff.total_seconds()

        if seconds < 120:
            return "minutely"
        if seconds < 7200:
            return "hourly"
        if seconds < 172800:
            return "daily"
        if seconds < 1209600:
            return "weekly"
        return "monthly"
