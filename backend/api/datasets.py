"""Dataset management API routes for time-series data."""

import uuid
from datetime import datetime

from fastapi import APIRouter, File, UploadFile, HTTPException
from pydantic import BaseModel

from services.s3_service import S3Service
from services.profiler import DataProfiler
from utils.helpers import detect_file_type, parse_time_series
from utils.logger import logger
from utils.auth import get_current_user
from fastapi import Depends

router = APIRouter()
s3 = S3Service()
profiler = DataProfiler()


class DatasetResponse(BaseModel):
    dataset_id: str
    name: str
    file_type: str
    size_bytes: int
    row_count: int
    columns: list
    time_column: str
    value_columns: list
    created_at: str
    status: str


@router.post("/upload", response_model=DatasetResponse)
async def upload_dataset(file: UploadFile = File(...), user: dict = Depends(get_current_user)):
    """Upload a time-series dataset."""
    logger.log("INFO", f"User {user.get('email')} uploading dataset: {file.filename}")
    try:
        file_type = detect_file_type(file.filename)
        if file_type not in ("csv", "json"):
            raise HTTPException(status_code=400, detail="Unsupported file type. Please upload CSV or JSON.")

        dataset_id = str(uuid.uuid4())[:8]
        contents = await file.read()
        size_bytes = len(contents)

        if size_bytes == 0:
            raise HTTPException(status_code=400, detail="File is empty.")
        if size_bytes > 50 * 1024 * 1024:
            raise HTTPException(status_code=400, detail="File exceeds 50MB limit.")

        df, time_col, value_cols = parse_time_series(contents, file_type)
        s3_key = f"datasets/{dataset_id}/{file.filename}"
        s3.upload_file(contents, s3_key, file_type)

        profile = profiler.profile(df, time_col, value_cols)

        metadata = {
            "dataset_id": dataset_id,
            "name": file.filename,
            "file_type": file_type,
            "size_bytes": size_bytes,
            "row_count": len(df),
            "columns": list(df.columns),
            "time_column": time_col,
            "value_columns": value_cols,
            "profile": profile,
            "s3_key": s3_key,
            "created_at": datetime.utcnow().isoformat(),
            "status": "active",
        }
        s3.save_metadata("datasets", dataset_id, metadata)
        logger.log("INFO", f"Dataset {dataset_id} successfully uploaded and profiled")

        return DatasetResponse(**{k: v for k, v in metadata.items() if k in DatasetResponse.model_fields})
    except Exception as e:
        logger.log("ERROR", f"Failed to upload dataset {file.filename}", {"error": str(e)})
        if isinstance(e, HTTPException):
            raise e
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/")
async def list_datasets():
    datasets = s3.list_metadata("datasets")
    return {"datasets": datasets, "total": len(datasets)}


@router.get("/{dataset_id}")
async def get_dataset(dataset_id: str):
    metadata = s3.get_metadata("datasets", dataset_id)
    if not metadata:
        raise HTTPException(status_code=404, detail="Dataset not found.")
    return metadata


@router.get("/{dataset_id}/profile")
async def get_profile(dataset_id: str):
    """Get automated data profile for a dataset."""
    metadata = s3.get_metadata("datasets", dataset_id)
    if not metadata:
        raise HTTPException(status_code=404, detail="Dataset not found.")
    return metadata.get("profile", {})


@router.delete("/{dataset_id}")
async def delete_dataset(dataset_id: str):
    metadata = s3.get_metadata("datasets", dataset_id)
    if not metadata:
        raise HTTPException(status_code=404, detail="Dataset not found.")
    s3.delete_file(metadata["s3_key"])
    s3.delete_metadata("datasets", dataset_id)
    return {"message": f"Dataset {dataset_id} deleted."}
