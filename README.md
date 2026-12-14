# DataSentinel AI — Intelligent Data Quality & Anomaly Monitoring Platform

## Private AI Engineering / Data Engineering Portfolio Project

An intelligent data quality monitoring and anomaly detection platform designed to ingest, validate, analyze, and monitor retail transaction data using automated data engineering pipelines and Machine Learning.

The system combines:

- Python-based data engineering pipelines
- PostgreSQL database for structured data storage
- Automated data quality validation
- Isolation Forest Machine Learning anomaly detection
- FastAPI backend for data access and incident management
- Streamlit interactive monitoring dashboard
- Docker-based development and deployment environment

---

# 📌 Project Overview

Modern data-driven applications depend on accurate, consistent, and reliable data.

However, real-world data pipelines frequently encounter:

- Missing or incomplete records
- Invalid transaction values
- Duplicate records
- Inconsistent data formats
- Unusual transaction patterns
- Unexpected data quality degradation

DataSentinel AI addresses these challenges through automated data validation, anomaly detection, and centralized monitoring.

The platform processes retail transaction data and identifies potentially problematic records before they affect downstream analytics and business decisions.

The system provides:

- Automated transaction ingestion
- Data validation and quarantine management
- Data quality scoring
- Machine Learning anomaly detection
- Automated incident generation
- REST API access
- Interactive monitoring and analytics dashboard
- Audit logging and incident tracking

---

# 🎯 Project Objectives

The main objectives are:

- Build a reliable data ingestion pipeline
- Automatically validate incoming transaction records
- Identify invalid and suspicious data
- Measure data quality using multiple quality dimensions
- Apply Machine Learning for anomaly detection
- Generate and manage data quality incidents
- Provide centralized data monitoring
- Maintain processing history and audit records
- Develop a scalable foundation for enterprise data observability

---

# 🧠 Machine Learning Model

## Algorithm Used

### Isolation Forest

The system uses the Isolation Forest algorithm for unsupervised anomaly detection.

Isolation Forest identifies unusual observations by isolating data points that behave differently from the majority of the dataset.

Why Isolation Forest?

- Supports unsupervised anomaly detection
- Identifies unusual transaction patterns
- Works without manually labeled anomaly data
- Suitable for detecting unexpected data behaviour
- Supports scalable anomaly monitoring workflows

### Model Configuration

- Algorithm: Isolation Forest
- Contamination: 0.03
- Random State: 42
- Framework: Scikit-learn

---

# 🔍 Data Quality Monitoring

The platform evaluates transaction data using multiple quality dimensions.

## Completeness

Measures whether required transaction fields contain valid values.

## Validity

Checks whether transaction values follow the expected validation rules.

## Uniqueness

Identifies duplicate transaction records.

## Consistency

Evaluates consistency between related transaction fields and business rules.

## Overall Data Quality Score

The system combines quality dimensions into a weighted data quality score.

The score provides a summarized indication of dataset reliability.

---

# 🚫 Data Validation & Quarantine

The ingestion pipeline validates incoming records before inserting them into the main transaction table.

Validation includes:

- Required field checks
- Missing value detection
- Invalid transaction checks
- Duplicate transaction detection
- Data consistency checks

Invalid records are separated into a quarantine table instead of being inserted into the valid transaction dataset.

This helps preserve data integrity and supports later investigation.

---

# 🏗 System Architecture

```text
Retail Transaction Dataset
          |
          v
Data Ingestion Pipeline
          |
          v
Data Validation
          |
     +----+----+
     |         |
     v         v
 Valid       Invalid
 Records     Records
     |         |
     v         v
PostgreSQL  Quarantine
     |
     v
Data Quality Analysis
     |
     v
Isolation Forest
     |
     v
Anomaly Detection
     |
     v
Incident Generation
     |
     v
FastAPI Backend
     |
     v
Streamlit Dashboard
     |
     v
Monitoring & Analytics
```

---

# 🖥 User Interface — Streamlit Dashboard

The frontend is developed using Streamlit.

The dashboard provides centralized visibility into pipeline execution, data quality, anomalies, and incidents.

## Dashboard Modules

### Overview Dashboard

Displays:

- Overall data quality score
- Total valid transactions
- Total quarantined records
- Detected anomalies
- Active incidents
- Latest pipeline execution status

### Data Quality Monitoring

Displays:

- Completeness score
- Validity score
- Uniqueness score
- Consistency score
- Overall quality score

### Anomaly Analytics

Displays:

- Detected anomalies
- Anomaly distribution
- Transaction-level anomaly information
- Anomaly monitoring statistics

### Incident Management

Allows users to:

- View generated incidents
- Filter incidents by severity
- Inspect incident details
- Acknowledge incidents
- Monitor incident status

### Pipeline Monitoring

Displays:

- Pipeline execution history
- Processing status
- Ingestion statistics
- Transaction processing information

### Audit History

Provides visibility into recorded system actions and incident acknowledgement activities.

---

# ⚙ Data Pipeline Workflow

The ingestion pipeline follows these stages:

1. Generate or receive retail transaction data.
2. Load incoming CSV records.
3. Validate transaction fields.
4. Identify invalid records.
5. Separate invalid records into quarantine.
6. Insert valid records into PostgreSQL.
7. Maintain pipeline execution history.
8. Prevent duplicate processing through idempotent ingestion.

---

# 🔄 Machine Learning Workflow

```text
Transaction Dataset
        |
        v
Data Preparation
        |
        v
Feature Processing
        |
        v
Isolation Forest
        |
        v
Anomaly Prediction
        |
        v
Anomaly Results
        |
        v
Incident Generation
        |
        v
Monitoring Dashboard
```

---

# 🔌 FastAPI Backend

The backend is developed using FastAPI.

It provides REST API endpoints for retrieving pipeline information, quality reports, anomaly results, incidents, and audit records.

## Main API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | API health check |
| GET | `/api/v1/runs` | Pipeline execution history |
| GET | `/api/v1/runs/{id}` | Pipeline run details |
| GET | `/api/v1/quality` | Quality reports |
| GET | `/api/v1/quality/{run_id}` | Run-specific quality report |
| GET | `/api/v1/anomalies` | Anomaly records |
| GET | `/api/v1/incidents` | Incident list |
| GET | `/api/v1/incidents/{id}` | Incident details |
| PATCH | `/api/v1/incidents/{id}/acknowledge` | Acknowledge an incident |
| GET | `/api/v1/audit-logs` | Audit history |

API authentication uses an API key for protected endpoints.

---

# 🗄 Database Design

The system uses PostgreSQL 17.

## Database Tables

- `pipeline_runs`
- `transactions`
- `quarantined_records`
- `data_quality_reports`
- `anomaly_results`
- `data_incidents`
- `audit_logs`

These tables maintain ingestion records, validated transactions, quality reports, anomaly results, incidents, and audit information.

---

# 🛠 Technology Stack

## Programming

- Python 3.13

## Data Engineering

- SQLAlchemy
- PostgreSQL 17
- Pandas
- NumPy

## Machine Learning

- Scikit-learn
- Isolation Forest

## Backend

- FastAPI
- Uvicorn
- Pydantic

## Frontend

- Streamlit

## Testing

- Pytest
- HTTPX

## Infrastructure

- Docker
- Docker Compose

## Development Tools

- Visual Studio Code
- PowerShell
- Git
- GitHub

---

# 📂 Project Structure

```text
DataSentinel_AI/
│
├── api/
│   ├── __init__.py
│   ├── main.py
│   ├── models.py
│   ├── schemas.py
│   └── dependencies.py
│
├── dashboard/
│   ├── __init__.py
│   ├── app.py
│   ├── client.py
│   └── metrics.py
│
├── db/
│   └── models.py
│
├── data/
│   ├── raw/
│   └── processed/
│
├── pipelines/
│   └── quality.py
│
├── ml/
│   └── anomaly_detector.py
│
├── scripts/
│   ├── run_pipeline.py
│   ├── run_intelligence.py
│   ├── check_intelligence.py
│   └── init_api_db.py
│
├── tests/
│   ├── test_api.py
│   ├── test_decisions.py
│   └── test_dashboard.py
│
├── docs/
│
├── Dockerfile
├── compose.yaml
├── config.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

---

# ⚙ Installation & Configuration

## Prerequisites

- Docker Desktop
- Git
- Visual Studio Code

## Configure Environment Variables

Create a `.env` file based on `.env.example`.

Configure:

- Database connection settings
- API authentication key

Never commit the actual `.env` file or API credentials to GitHub.

## Build Docker Images

```powershell
docker compose --profile tools build pipeline
```

## Start Backend Services

```powershell
docker compose up -d api
```

## Run Data Pipeline

```powershell
docker compose --profile tools run --rm pipeline python -m scripts.run_pipeline
```

## Run Machine Learning Analysis

```powershell
docker compose --profile tools run --rm pipeline python -m scripts.run_intelligence --run-id 1
```

## Start Dashboard

```powershell
docker compose build dashboard
docker compose up -d dashboard
```

---

# ▶ Application Access

| Service | URL |
|---|---|
| Streamlit Dashboard | http://localhost:8501 |
| FastAPI | http://localhost:8000 |
| Swagger API Documentation | http://localhost:8000/docs |
| PostgreSQL | localhost:5434 |

---

# 🧪 Testing

The project uses Pytest for automated testing.

Testing covers:

- Data validation
- Pipeline execution
- Duplicate prevention
- Anomaly detection decisions
- API endpoint functionality
- Incident acknowledgement
- Dashboard functionality

Run the test suite:

```powershell
docker compose --profile tools run --rm pipeline python -m pytest tests/ -v
```

---

# 📊 Current Project Results

Initial synthetic retail dataset:

- Total generated records: 10,000
- Valid transactions: 9,800
- Quarantined records: 200

Initial Machine Learning analysis:

- Data quality score: 83.41
- Transactions analyzed: 9,800
- Detected anomalies: 294
- Generated incidents: 294

Initial incident severity distribution:

- Critical: 0
- High: 68
- Medium: 136
- Low: 90

These figures represent the initial development dataset and execution results, not production performance benchmarks.

---

# 🔐 Security & Reliability

The platform includes:

- API-key authentication for protected API endpoints
- Environment-based configuration
- Separation of valid and invalid records
- Idempotent ingestion
- Persistent PostgreSQL storage
- Audit logging
- Docker-based service isolation

The current authentication implementation is intended for local development and portfolio demonstration.

---

# 🚀 Future Improvements

Planned enhancements:

- Real-time data ingestion
- Apache Kafka integration
- Advanced anomaly detection models
- Automated data quality alerts
- Email and notification integrations
- Role-based access control
- Multi-dataset monitoring
- Cloud deployment
- Distributed pipeline orchestration
- Data lineage and observability
- AI-powered incident explanations
- Automated data remediation

---

# 👨‍💻 Developed By

**Private AI Engineering & Data Engineering Portfolio Project**

Built with ❤️ using Python, Machine Learning, FastAPI, PostgreSQL, Streamlit, and Docker.

**GitHub Repository:**  
[DataSentinel AI](https://github.com/IleeshaUdari/DataSentinel_AI)

