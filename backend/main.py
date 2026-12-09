"""
SignalWatch AI — FastAPI Backend Entry Point
Data anomaly detection platform for time-series data.
"""

import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from mangum import Mangum

load_dotenv()

from api.datasets import router as datasets_router
from api.analysis import router as analysis_router
from api.monitoring import router as monitoring_router
from api.health import router as health_router

app = FastAPI(
    title="SignalWatch AI",
    description="Automated anomaly detection for time-series data",
    version="1.0.0",
)

cors_origins = [
    os.getenv("CORS_ORIGINS", "*"),
    "http://localhost:5173",
    "http://localhost:8000"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router, prefix="/api", tags=["Health"])
app.include_router(datasets_router, prefix="/api/datasets", tags=["Datasets"])
app.include_router(analysis_router, prefix="/api/analysis", tags=["Analysis"])
app.include_router(monitoring_router, prefix="/api/monitoring", tags=["Monitoring"])

handler = Mangum(app)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host=os.getenv("API_HOST", "0.0.0.0"), port=int(os.getenv("API_PORT", "8000")), reload=True)
