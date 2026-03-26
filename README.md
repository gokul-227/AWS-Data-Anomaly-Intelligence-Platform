# SignalWatch AI — Data Anomaly Intelligence Platform

A serverless anomaly detection platform for time-series data. Upload datasets and automatically detect unusual patterns such as spikes, drops, and abnormal behavior using AI-powered analysis.

## 🚀 Tech Stack

### Frontend
- React 18 + Vite + Tailwind CSS + Chart.js

### Backend (Serverless)
- Python 3.11 + FastAPI + scikit-learn + Pandas + NumPy

### AWS Services
- **S3** — Dataset storage + frontend hosting
- **Lambda** — Backend compute (512MB)
- **API Gateway** — HTTP API
- **EventBridge** — Scheduled monitoring

### Infrastructure
- Terraform

## 🏗️ Architecture

```
User ──▶ S3 (Frontend) ──▶ API Gateway ──▶ Lambda (FastAPI)
                                              │
                      ┌───────────────────────┼────────────────┐
                      ▼                       ▼                ▼
                S3 (Datasets)         AI Engine          EventBridge
                                (IsoForest/Z/IQR)       (Scheduler)
```

## 📂 Project Structure

```
├── frontend/           # React + Vite + Tailwind + Chart.js
│   └── src/
│       ├── pages/      # Login, Dashboard, Upload, Analysis, Monitor
│       └── components/ # TimeSeriesChart, AnomalySummary
├── backend/
│   ├── api/            # FastAPI routes (datasets, analysis, monitoring)
│   ├── services/       # S3 service, Data profiler
│   ├── ai/             # Anomaly Detector, Trend Analyzer, Explainer
│   └── utils/          # Time-series parsing utilities
├── infra/              # Terraform (S3, Lambda, API Gateway, EventBridge)
├── scripts/            # deploy.sh, destroy.sh
├── data/               # Sample time-series data with injected anomalies
└── docs/               # Architecture diagram
```

## ✅ Features

- **Dataset Upload** — CSV/JSON time-series data
- **Auto Profiling** — Statistics, time range, frequency detection
- **3 Detection Methods** — Isolation Forest, Z-Score, IQR
- **Sensitivity Control** — Adjustable contamination threshold
- **Anomaly Highlighting** — Red dots on time-series charts
- **Trend Analysis** — Moving averages, direction, volatility
- **AI Explanations** — Human-readable anomaly reasons
- **Severity Distribution** — High/Medium/Low classification
- **Scheduled Monitoring** — EventBridge-powered recurring checks
- **Monitor Management** — Create, toggle, delete monitors

## 🛠 Setup

### Local Development

```bash
git clone https://github.com/gokul-r-7/AWS-Data-Anomaly-Intelligence-Platform.git
cd AWS-Data-Anomaly-Intelligence-Platform

# Backend
cd backend && pip install -r requirements.txt && python main.py

# Frontend (new terminal)
cd frontend && npm install && npm run dev
```

### Deploy / Destroy

```bash
chmod +x scripts/deploy.sh scripts/destroy.sh
./scripts/deploy.sh    # Deploy to AWS
./scripts/destroy.sh   # Tear down all resources
```

## 📡 API Documentation

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/health` | Health check |
| `POST` | `/api/datasets/upload` | Upload time-series data |
| `GET` | `/api/datasets/` | List datasets |
| `GET` | `/api/datasets/{id}/profile` | Get data profile |
| `POST` | `/api/analysis/detect` | Run anomaly detection |
| `GET` | `/api/analysis/history` | Analysis history |
| `POST` | `/api/monitoring/create` | Create scheduled monitor |
| `GET` | `/api/monitoring/` | List monitors |
| `PUT` | `/api/monitoring/{id}/toggle` | Enable/disable monitor |

## 🔒 Security

- IAM least privilege roles
- S3 encryption (AES-256)
- Environment variable configuration

## 📄 License

MIT
