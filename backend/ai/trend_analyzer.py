"""Trend analyzer — moving averages and change detection."""

import pandas as pd
import numpy as np


class TrendAnalyzer:
    """Analyzes trends in time-series data."""

    def analyze(self, df: pd.DataFrame, time_col: str, value_cols: list) -> dict:
        """Analyze trends across value columns."""
        trends = {}

        for col in value_cols:
            if col not in df.columns:
                continue
            series = pd.to_numeric(df[col], errors="coerce").fillna(0)

            # Moving averages
            ma7 = series.rolling(window=min(7, len(series)), min_periods=1).mean()
            ma30 = series.rolling(window=min(30, len(series)), min_periods=1).mean()

            # Overall trend direction
            if len(series) >= 2:
                first_half = series[: len(series) // 2].mean()
                second_half = series[len(series) // 2 :].mean()
                if second_half > first_half * 1.05:
                    direction = "increasing"
                elif second_half < first_half * 0.95:
                    direction = "decreasing"
                else:
                    direction = "stable"
            else:
                direction = "insufficient_data"

            # Volatility
            volatility = float(series.std() / series.mean()) if series.mean() != 0 else 0

            # Recent change
            recent_pct_change = 0
            if len(series) >= 10:
                recent = series.tail(5).mean()
                prior = series.tail(10).head(5).mean()
                if prior != 0:
                    recent_pct_change = round((recent - prior) / prior * 100, 2)

            trends[col] = {
                "direction": direction,
                "volatility": round(volatility, 4),
                "recent_change_pct": recent_pct_change,
                "moving_avg_7": list(ma7.round(2).tail(30)),
                "moving_avg_30": list(ma30.round(2).tail(30)),
            }

        return trends
