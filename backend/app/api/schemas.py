from datetime import datetime
from typing import Any
from pydantic import BaseModel, Field


# ── Log ingestion ────────────────────────────────────────────────────────────

class LogIngestRequest(BaseModel):
    source: str = Field(..., examples=["auth_service", "file_server", "iam"])
    event_type: str = Field(..., examples=["login", "failed_login", "file_access", "privilege_change"])
    username: str | None = None
    ip_address: str | None = None
    timestamp: datetime | None = None
    success: bool | None = None
    country: str | None = None
    city: str | None = None
    latitude: float | None = None
    longitude: float | None = None
    file_path: str | None = None
    privilege_level: str | None = None
    raw: dict[str, Any] | None = None


class LogResponse(BaseModel):
    id: str
    source: str
    event_type: str
    username: str | None
    ip_address: str | None
    timestamp: datetime
    success: bool | None
    country: str | None
    city: str | None
    latitude: float | None
    longitude: float | None
    file_path: str | None
    privilege_level: str | None

    model_config = {"from_attributes": True}


class LogBatchRequest(BaseModel):
    logs: list[LogIngestRequest]


# ── Alerts ───────────────────────────────────────────────────────────────────

class AlertResponse(BaseModel):
    id: str
    rule: str
    severity: str
    username: str | None
    ip_address: str | None
    description: str
    status: str
    timestamp: datetime
    resolved_at: datetime | None
    log_ids: list[str] | None
    response_actions: list[dict] | None

    model_config = {"from_attributes": True}


class AlertStatusUpdate(BaseModel):
    status: str = Field(..., pattern="^(open|investigating|resolved)$")


# ── Response actions ─────────────────────────────────────────────────────────

class BlockIPRequest(BaseModel):
    ip_address: str
    reason: str
    alert_id: str | None = None


class MarkSuspiciousRequest(BaseModel):
    username: str
    reason: str
    alert_id: str | None = None


class OpenTicketRequest(BaseModel):
    title: str
    description: str
    severity: str = Field(..., pattern="^(low|medium|high|critical)$")
    alert_id: str


class TicketResponse(BaseModel):
    id: str
    title: str
    description: str
    severity: str
    status: str
    alert_id: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class BlockedIPResponse(BaseModel):
    ip_address: str
    reason: str
    blocked_at: datetime
    alert_id: str | None

    model_config = {"from_attributes": True}


class SuspiciousAccountResponse(BaseModel):
    username: str
    reason: str
    flagged_at: datetime
    alert_id: str | None

    model_config = {"from_attributes": True}


# ── Search ───────────────────────────────────────────────────────────────────

class LogSearchParams(BaseModel):
    username: str | None = None
    ip_address: str | None = None
    event_type: str | None = None
    source: str | None = None
    from_time: datetime | None = None
    to_time: datetime | None = None
    size: int = Field(default=50, le=500)


class StatsResponse(BaseModel):
    total_logs: int
    total_alerts: int
    open_alerts: int
    blocked_ips: int
    suspicious_accounts: int
    alerts_by_severity: dict[str, int]
    alerts_by_rule: dict[str, int]
    recent_events_per_hour: list[dict]
