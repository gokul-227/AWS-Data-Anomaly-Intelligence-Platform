"""
AI Anomaly Detector — Multi-method anomaly detection engine.

Supports Isolation Forest, Z-Score, and IQR-based detection
for time-series data. All lightweight, Lambda-compatible.
"""

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest


class AnomalyDetector:
    """Detects anomalies in time-series data using multiple methods."""

    def detect(
        self,
        df: pd.DataFrame,
        time_col: str,
        value_cols: list,
        method: str = "isolation_forest",
        contamination: float = 0.05,
    ) -> dict:
        """
        Run anomaly detection on the dataframe.

        Returns dict with anomalies list, anomaly_count, summary, chart_data.
        """
        methods = {
            "isolation_forest": self._isolation_forest,
            "zscore": self._zscore,
            "iqr": self._iqr,
        }

        detect_fn = methods.get(method, self._isolation_forest)
        return detect_fn(df, time_col, value_cols, contamination)

    def _isolation_forest(
        self, df: pd.DataFrame, time_col: str, value_cols: list, contamination: float
    ) -> dict:
        """Isolation Forest anomaly detection."""
        numeric_df = df[value_cols].apply(pd.to_numeric, errors="coerce").fillna(0)

        model = IsolationForest(
            contamination=contamination,
            random_state=42,
            n_estimators=100,
        )
        predictions = model.fit_predict(numeric_df)
        scores = model.decision_function(numeric_df)

        return self._format_results(df, time_col, value_cols, predictions, scores)

    def _zscore(
        self, df: pd.DataFrame, time_col: str, value_cols: list, contamination: float
    ) -> dict:
        """Z-Score based anomaly detection (|z| > 3)."""
        numeric_df = df[value_cols].apply(pd.to_numeric, errors="coerce").fillna(0)
        z_scores = np.abs((numeric_df - numeric_df.mean()) / numeric_df.std().replace(0, 1))
        max_z = z_scores.max(axis=1)

        threshold = 3.0
        predictions = np.where(max_z > threshold, -1, 1)
        scores = -max_z.values

        return self._format_results(df, time_col, value_cols, predictions, scores)

    def _iqr(
        self, df: pd.DataFrame, time_col: str, value_cols: list, contamination: float
    ) -> dict:
        """IQR-based anomaly detection."""
        numeric_df = df[value_cols].apply(pd.to_numeric, errors="coerce").fillna(0)

        q1 = numeric_df.quantile(0.25)
        q3 = numeric_df.quantile(0.75)
        iqr = q3 - q1
        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr

        is_outlier = ((numeric_df < lower) | (numeric_df > upper)).any(axis=1)
        predictions = np.where(is_outlier, -1, 1)
        scores = np.zeros(len(df))

        return self._format_results(df, time_col, value_cols, predictions, scores)

    def _format_results(
        self,
        df: pd.DataFrame,
        time_col: str,
        value_cols: list,
        predictions: np.ndarray,
        scores: np.ndarray,
    ) -> dict:
        """Format detection results into a standardized structure."""
        anomalies = []
        chart_data = []

        for i, row in df.iterrows():
            is_anomaly = predictions[i] == -1
            point = {
                "index": int(i),
                "timestamp": str(row.get(time_col, i)),
                "is_anomaly": is_anomaly,
                "score": round(float(scores[i]), 4) if i < len(scores) else 0,
            }
            for col in value_cols:
                point[col] = float(row[col]) if pd.notna(row.get(col)) else 0

            chart_data.append(point)
            if is_anomaly:
                anomalies.append(point)

        anomaly_count = int(np.sum(predictions == -1))
        summary = {
            "total_points": len(df),
            "anomaly_count": anomaly_count,
            "anomaly_percentage": round(anomaly_count / len(df) * 100, 2) if len(df) > 0 else 0,
            "severity_distribution": {
                "high": len([a for a in anomalies if abs(a.get("score", 0)) > 0.3]),
                "medium": len([a for a in anomalies if 0.1 < abs(a.get("score", 0)) <= 0.3]),
                "low": len([a for a in anomalies if abs(a.get("score", 0)) <= 0.1]),
            },
        }

        return {
            "anomalies": anomalies,
            "anomaly_count": anomaly_count,
            "summary": summary,
            "chart_data": chart_data,
        }
