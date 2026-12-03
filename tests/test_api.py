import os
os.environ.setdefault('API_KEY', 'test-secret')
from datetime import datetime, timezone
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool
from db.models import Base, PipelineRun, Transaction, DataIncident, DataQualityReport, AnomalyResult
from api.models import AuditLog
from api.main import app
from api.dependencies import get_db
import pytest

@pytest.fixture
def client():
    engine = create_engine('sqlite+pysqlite://', connect_args={'check_same_thread': False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    factory = sessionmaker(engine, expire_on_commit=False)
    with factory.begin() as s:
        run = PipelineRun(source_name='sample.csv', file_sha256='a'*64, status='completed', total_rows=1, valid_rows=1, quarantined_rows=0)
        s.add(run)
        s.flush()
        tx = Transaction(pipeline_run_id=run.id, source_name='sample.csv', transaction_id='T1', customer_id='C1', product_id='P1', transaction_date='2026-11-17', quantity=1, unit_price_cents=100, currency='USD', country='US')
        s.add(tx)
        s.flush()
        s.add(DataIncident(pipeline_run_id=run.id, transaction_id=tx.id, severity='high', title='Review transaction', description='Anomalous', recommended_action='Investigate', status='open'))
        s.add(DataQualityReport(pipeline_run_id=run.id, total_rows=1, valid_rows=1, quarantined_rows=0, completeness_score=100, validity_score=100, uniqueness_score=100, consistency_score=100, overall_score=100, metrics={}))
        s.add(AnomalyResult(pipeline_run_id=run.id, transaction_id=tx.id, anomaly_score=0.1, is_anomaly=True, model_name='IsolationForest'))
    def override_db():
        with factory() as s:
            yield s
    app.dependency_overrides[get_db] = override_db
    # TestClient without context manager avoids startup DB connection to real PostgreSQL.
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
    engine.dispose()

def auth():
    return {'X-API-Key': 'test-secret'}

def test_health(client):
    assert client.get('/health').status_code == 200

def test_requires_key(client):
    assert client.get('/api/v1/runs').status_code == 401

def test_runs(client):
    response = client.get('/api/v1/runs', headers=auth())
    assert response.status_code == 200
    assert response.json()['total'] == 1

def test_quality(client):
    response = client.get('/api/v1/quality/1', headers=auth())
    assert response.status_code == 200
    assert response.json()['overall_score'] == 100

def test_anomalies_filter(client):
    response = client.get('/api/v1/anomalies?is_anomaly=true', headers=auth())
    assert response.status_code == 200
    assert response.json()['total'] == 1

def test_incident_acknowledge_audited(client):
    response = client.patch('/api/v1/incidents/1/acknowledge', headers=auth(), json={'actor':'tester','note':'Checked sample incident'})
    assert response.status_code == 200, response.text
    assert response.json()['status'] == 'acknowledged'
    logs = client.get('/api/v1/audit-logs', headers=auth()).json()
    assert logs['total'] == 1
    assert logs['items'][0]['actor'] == 'tester'
    second = client.patch('/api/v1/incidents/1/acknowledge', headers=auth(), json={'actor':'tester','note':'Second attempt'})
    assert second.status_code == 409

def test_pagination_validation(client):
    assert client.get('/api/v1/incidents?limit=101', headers=auth()).status_code == 422

def test_missing_incident(client):
    assert client.get('/api/v1/incidents/999', headers=auth()).status_code == 404
