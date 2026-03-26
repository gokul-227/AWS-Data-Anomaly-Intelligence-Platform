"""Rule-based anomaly explainer — generates human-readable explanations."""

import pandas as pd
import numpy as np


class AnomalyExplainer:
    """Generates natural-language explanations for detected anomalies."""

    def explain(self, anomalies: list, df: pd.DataFrame, time_col: str, value_cols: list) -> list:
        """Generate explanations for each anomaly."""
        explanations = []

        # Precompute stats
        stats = {}
        for col in value_cols:
            if col in df.columns:
                series = pd.to_numeric(df[col], errors="coerce").dropna()
                stats[col] = {
                    "mean": float(series.mean()),
                    "std": float(series.std()),
                    "median": float(series.median()),
                    "q1": float(series.quantile(0.25)),
                    "q3": float(series.quantile(0.75)),
                }

        for anomaly in anomalies:
            reasons = []

            for col in value_cols:
                if col not in anomaly or col not in stats:
                    continue

                value = anomaly[col]
                col_stats = stats[col]
                mean = col_stats["mean"]
                std = col_stats["std"]
                median = col_stats["median"]

                if std > 0:
                    z = abs(value - mean) / std
                else:
                    z = 0

                deviation_pct = abs(value - mean) / mean * 100 if mean != 0 else 0

                if value > col_stats["q3"] * 1.5:
                    reasons.append(
                        f"Unusually high {col} ({value:.2f}) — {deviation_pct:.1f}% above average ({mean:.2f}). "
                        f"This is a significant spike that exceeds normal upper bounds."
                    )
                elif value < col_stats["q1"] * 0.5 or (col_stats["q1"] > 0 and value < 0):
                    reasons.append(
                        f"Unusually low {col} ({value:.2f}) — {deviation_pct:.1f}% below average ({mean:.2f}). "
                        f"This drop may indicate a system issue or missing data."
                    )
                elif z > 2:
                    direction = "above" if value > mean else "below"
                    reasons.append(
                        f"Abnormal {col} ({value:.2f}) — {z:.1f} standard deviations {direction} the mean. "
                        f"This deviation suggests unexpected behavior."
                    )

            explanation = " | ".join(reasons) if reasons else "Anomalous pattern detected across multiple metrics."
            explanations.append(explanation)

        return explanations
