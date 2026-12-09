# SignalWatch AI Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                      SIGNALWATCH AI                             │
│              Data Anomaly Intelligence Platform                 │
└─────────────────────────────────────────────────────────────────┘

┌──────────────┐     ┌──────────────────────┐
│   Browser    │────▶│   S3 Static Hosting  │
│   (User)     │     │   (React Frontend)   │
└──────┬───────┘     └──────────────────────┘
       │ API Requests
       ▼
┌──────────────────────┐
│    API Gateway       │
│    (HTTP API)        │
└──────────┬───────────┘
           │
           ▼
┌──────────────────────┐     ┌──────────────────────┐
│   Lambda Function    │────▶│   S3 Bucket          │
│   (FastAPI + Mangum) │     │   (Datasets +        │
│                      │     │    Metadata +         │
│   ┌──────────────┐   │     │    Analysis Results)  │
│   │ Anomaly      │   │     └──────────────────────┘
│   │ Detector     │   │
│   │ (IsoForest,  │   │     ┌──────────────────────┐
│   │  Z-Score,    │   │     │   EventBridge        │
│   │  IQR)        │   │◀────│   (Scheduled         │
│   └──────────────┘   │     │    Monitoring)        │
│   ┌──────────────┐   │     └──────────────────────┘
│   │ Trend        │   │
│   │ Analyzer     │   │
│   └──────────────┘   │
│   ┌──────────────┐   │
│   │ Anomaly      │   │
│   │ Explainer    │   │
│   └──────────────┘   │
└──────────────────────┘

Data Flow:
1. User uploads time-series CSV/JSON ──▶ S3
2. Auto-profiling generates dataset statistics
3. User triggers anomaly detection (IF/Z-Score/IQR)
4. AI detects anomalies + analyzes trends
5. Explainer generates human-readable reasons
6. Results visualized with highlighted anomalies
7. EventBridge triggers scheduled monitoring
```
