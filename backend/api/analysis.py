"""Analysis API — trigger anomaly detection and retrieve results."""

import uuid
from datetime import datetime

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Optional

from services.s3_service import S3Service
from ai.anomaly_detector import AnomalyDetector
from ai.trend_analyzer import TrendAnalyzer
from ai.explainer import AnomalyExplainer
from utils.helpers import parse_time_series
from utils.auth import get_current_user

router = APIRouter()
s3 = S3Service()
detector = AnomalyDetector()
trend_analyzer = TrendAnalyzer()
explainer = AnomalyExplainer()


class AnalysisRequest(BaseModel):
    dataset_id: str
    method: str = "isolation_forest"  # isolation_forest, zscore, iqr
    sensitivity: float = 0.05


class AnalysisResponse(BaseModel):
    analysis_id: str
    dataset_id: str
    method: str
    total_points: int
    anomaly_count: int
    anomaly_percentage: float
    anomalies: list
    trend: dict
    summary: dict
    created_at: str


@router.post("/detect", response_model=AnalysisResponse)
async def detect_anomalies(request: AnalysisRequest, user: dict = Depends(get_current_user)):
    """Run anomaly detection on a dataset."""
    metadata = s3.get_metadata("datasets", request.dataset_id)
    if not metadata:
        raise HTTPException(status_code=404, detail="Dataset not found.")

    content = s3.download_file(metadata["s3_key"])
    df, time_col, value_cols = parse_time_series(content, metadata["file_type"])

    # Run anomaly detection
    results = detector.detect(
        df=df,
        time_col=time_col,
        value_cols=value_cols,
        method=request.method,
        contamination=request.sensitivity,
    )

    # Analyze trends
    trend = trend_analyzer.analyze(df, time_col, value_cols)

    # Generate explanations
    explanations = explainer.explain(results["anomalies"], df, time_col, value_cols)
    for i, anomaly in enumerate(results["anomalies"]):
        anomaly["explanation"] = explanations[i] if i < len(explanations) else ""

    analysis_id = str(uuid.uuid4())[:8]
    analysis = {
        "analysis_id": analysis_id,
        "dataset_id": request.dataset_id,
        "method": request.method,
        "total_points": len(df),
        "anomaly_count": results["anomaly_count"],
        "anomaly_percentage": round(results["anomaly_count"] / len(df) * 100, 2),
        "anomalies": results["anomalies"][:200],
        "trend": trend,
        "summary": results["summary"],
        "chart_data": results.get("chart_data", [])[:500],
        "created_at": datetime.utcnow().isoformat(),
    }
    s3.save_metadata("analyses", analysis_id, analysis)

    return AnalysisResponse(**{k: v for k, v in analysis.items() if k in AnalysisResponse.model_fields})


@router.get("/history")
async def analysis_history(dataset_id: Optional[str] = None, user: dict = Depends(get_current_user)):
    records = s3.list_metadata("analyses")
    if dataset_id:
        records = [r for r in records if r.get("dataset_id") == dataset_id]
    records.sort(key=lambda x: x.get("created_at", ""), reverse=True)
    return {"analyses": records[:20], "total": len(records)}


@router.get("/{analysis_id}")
async def get_analysis(analysis_id: str, user: dict = Depends(get_current_user)):
    record = s3.get_metadata("analyses", analysis_id)
    if not record:
        raise HTTPException(status_code=404, detail="Analysis not found.")
    return record
