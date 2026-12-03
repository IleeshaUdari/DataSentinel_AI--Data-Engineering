from typing import Literal
from fastapi import Depends, FastAPI, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.orm import Session
from db.models import Base, PipelineRun, DataQualityReport, AnomalyResult, DataIncident
from api.models import AuditLog
from api.schemas import (RunOut, QualityOut, AnomalyOut, IncidentOut, AcknowledgeIn, AuditOut, Page)
from api.dependencies import get_db, require_api_key
from config import make_engine

app = FastAPI(title='DataSentinel AI API', version='0.3.0')

@app.get('/health')
def health():
    return {'status': 'ok', 'service': 'datasentinel-api'}

# Authentication applies to all /api/v1 routes.
from fastapi import APIRouter
router = APIRouter(prefix='/api/v1', dependencies=[Depends(require_api_key)])

def paginate(db: Session, statement, model, limit: int, offset: int):
    # Preserve all WHERE predicates when calculating total.
    count_stmt = select(func.count()).select_from(statement.order_by(None).subquery())
    total = db.scalar(count_stmt) or 0
    items = db.scalars(statement.limit(limit).offset(offset)).all()
    return {'items': items, 'total': total, 'limit': limit, 'offset': offset}

@router.get('/runs', response_model=Page[RunOut])
def list_runs(limit: int = Query(20, ge=1, le=100), offset: int = Query(0, ge=0), db: Session = Depends(get_db)):
    return paginate(db, select(PipelineRun).order_by(PipelineRun.id.desc()), PipelineRun, limit, offset)

@router.get('/runs/{run_id}', response_model=RunOut)
def get_run(run_id: int, db: Session = Depends(get_db)):
    item = db.get(PipelineRun, run_id)
    if item is None:
        raise HTTPException(404, 'Run not found')
    return item

@router.get('/quality', response_model=Page[QualityOut])
def list_quality(limit: int = Query(20, ge=1, le=100), offset: int = Query(0, ge=0), db: Session = Depends(get_db)):
    return paginate(db, select(DataQualityReport).order_by(DataQualityReport.id.desc()), DataQualityReport, limit, offset)

@router.get('/quality/{run_id}', response_model=QualityOut)
def get_quality(run_id: int, db: Session = Depends(get_db)):
    item = db.scalar(select(DataQualityReport).where(DataQualityReport.pipeline_run_id == run_id))
    if item is None:
        raise HTTPException(404, 'Quality report not found')
    return item

@router.get('/anomalies', response_model=Page[AnomalyOut])
def list_anomalies(run_id: int | None = None, is_anomaly: bool | None = None,
                   limit: int = Query(20, ge=1, le=100), offset: int = Query(0, ge=0), db: Session = Depends(get_db)):
    stmt = select(AnomalyResult)
    if run_id is not None:
        stmt = stmt.where(AnomalyResult.pipeline_run_id == run_id)
    if is_anomaly is not None:
        stmt = stmt.where(AnomalyResult.is_anomaly == is_anomaly)
    return paginate(db, stmt.order_by(AnomalyResult.id.desc()), AnomalyResult, limit, offset)

@router.get('/incidents', response_model=Page[IncidentOut])
def list_incidents(run_id: int | None = None, severity: Literal['critical','high','medium','low'] | None = None,
                   status: Literal['open','acknowledged'] | None = None,
                   limit: int = Query(20, ge=1, le=100), offset: int = Query(0, ge=0), db: Session = Depends(get_db)):
    stmt = select(DataIncident)
    if run_id is not None:
        stmt = stmt.where(DataIncident.pipeline_run_id == run_id)
    if severity is not None:
        stmt = stmt.where(DataIncident.severity == severity)
    if status is not None:
        stmt = stmt.where(DataIncident.status == status)
    return paginate(db, stmt.order_by(DataIncident.id.desc()), DataIncident, limit, offset)

@router.get('/incidents/{incident_id}', response_model=IncidentOut)
def get_incident(incident_id: int, db: Session = Depends(get_db)):
    item = db.get(DataIncident, incident_id)
    if item is None:
        raise HTTPException(404, 'Incident not found')
    return item

@router.patch('/incidents/{incident_id}/acknowledge', response_model=IncidentOut)
def acknowledge(incident_id: int, payload: AcknowledgeIn, db: Session = Depends(get_db)):
    try:
        # Row lock protects against concurrent acknowledgements in PostgreSQL.
        item = db.scalar(select(DataIncident).where(DataIncident.id == incident_id).with_for_update())
        if item is None:
            raise HTTPException(404, 'Incident not found')
        if item.status != 'open':
            raise HTTPException(409, 'Incident already acknowledged or not open')
        item.status = 'acknowledged'
        db.add(AuditLog(incident_id=item.id, actor=payload.actor, action='incident.acknowledged', details=payload.note))
        db.commit()
        db.refresh(item)
        return item
    except Exception:
        db.rollback()
        raise

@router.get('/audit-logs', response_model=Page[AuditOut])
def list_audit_logs(incident_id: int | None = None, limit: int = Query(20, ge=1, le=100),
                    offset: int = Query(0, ge=0), db: Session = Depends(get_db)):
    stmt = select(AuditLog)
    if incident_id is not None:
        stmt = stmt.where(AuditLog.incident_id == incident_id)
    return paginate(db, stmt.order_by(AuditLog.id.desc()), AuditLog, limit, offset)

app.include_router(router)
