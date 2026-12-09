"""Monitoring API — configure scheduled anomaly checks."""

import uuid
from datetime import datetime

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Optional

from services.s3_service import S3Service
from utils.auth import get_current_user

router = APIRouter()
s3 = S3Service()


class MonitorConfig(BaseModel):
    dataset_id: str
    name: str
    schedule: str = "daily"  # daily, hourly, weekly
    method: str = "isolation_forest"
    sensitivity: float = 0.05
    alert_threshold: int = 5


@router.post("/create")
async def create_monitor(config: MonitorConfig, user: dict = Depends(get_current_user)):
    """Create a monitoring configuration."""
    metadata = s3.get_metadata("datasets", config.dataset_id)
    if not metadata:
        raise HTTPException(status_code=404, detail="Dataset not found.")

    monitor_id = str(uuid.uuid4())[:8]
    monitor = {
        "monitor_id": monitor_id,
        **config.model_dump(),
        "enabled": True,
        "last_run": None,
        "alert_count": 0,
        "created_at": datetime.utcnow().isoformat(),
    }
    s3.save_metadata("monitors", monitor_id, monitor)
    return monitor


@router.get("/")
async def list_monitors(user: dict = Depends(get_current_user)):
    monitors = s3.list_metadata("monitors")
    return {"monitors": monitors, "total": len(monitors)}


@router.put("/{monitor_id}/toggle")
async def toggle_monitor(monitor_id: str, user: dict = Depends(get_current_user)):
    monitor = s3.get_metadata("monitors", monitor_id)
    if not monitor:
        raise HTTPException(status_code=404, detail="Monitor not found.")
    monitor["enabled"] = not monitor["enabled"]
    s3.save_metadata("monitors", monitor_id, monitor)
    return monitor


@router.delete("/{monitor_id}")
async def delete_monitor(monitor_id: str, user: dict = Depends(get_current_user)):
    s3.delete_metadata("monitors", monitor_id)
    return {"message": f"Monitor {monitor_id} deleted."}
