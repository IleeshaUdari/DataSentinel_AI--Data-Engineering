from datetime import datetime
from typing import Generic, TypeVar
from pydantic import BaseModel, ConfigDict, Field

class ORMModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)

class RunOut(ORMModel):
    id: int
    source_name: str
    status: str
    total_rows: int
    valid_rows: int
    quarantined_rows: int
    started_at: datetime
    finished_at: datetime | None

class QualityOut(ORMModel):
    id: int
    pipeline_run_id: int
    total_rows: int
    valid_rows: int
    quarantined_rows: int
    completeness_score: float
    validity_score: float
    uniqueness_score: float
    consistency_score: float
    overall_score: float
    metrics: dict
    created_at: datetime

class AnomalyOut(ORMModel):
    id: int
    pipeline_run_id: int
    transaction_id: int
    anomaly_score: float
    is_anomaly: bool
    model_name: str
    created_at: datetime

class IncidentOut(ORMModel):
    id: int
    pipeline_run_id: int
    transaction_id: int
    severity: str
    title: str
    description: str
    recommended_action: str
    status: str
    created_at: datetime

class AcknowledgeIn(BaseModel):
    actor: str = Field(min_length=2, max_length=100, pattern=r'^[A-Za-z0-9_.@-]+$')
    note: str = Field(min_length=3, max_length=1000)

class AuditOut(ORMModel):
    id: int
    incident_id: int | None
    actor: str
    action: str
    details: str
    created_at: datetime

T = TypeVar("T")

class Page(BaseModel, Generic[T]):
    items: list[T]
    total: int
    limit: int
    offset: int
