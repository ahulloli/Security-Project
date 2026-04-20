from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from elasticsearch import AsyncElasticsearch

from app.core.database import get_db
from app.core.elasticsearch import get_es
from app.api.schemas import (
    AlertResponse, AlertStatusUpdate,
    BlockIPRequest, MarkSuspiciousRequest, OpenTicketRequest,
    BlockedIPResponse, SuspiciousAccountResponse, TicketResponse, StatsResponse,
)
from app.services import alert_service

router = APIRouter(prefix="/api/alerts", tags=["alerts"])


@router.get("", response_model=list[AlertResponse])
async def list_alerts(
    status: str | None = Query(None, pattern="^(open|investigating|resolved)$"),
    limit: int = Query(100, le=500),
    db: AsyncSession = Depends(get_db),
):
    return await alert_service.list_alerts(db, status=status, limit=limit)


@router.get("/{alert_id}", response_model=AlertResponse)
async def get_alert(alert_id: str, db: AsyncSession = Depends(get_db)):
    alert = await alert_service.get_alert(db, alert_id)
    if not alert:
        raise HTTPException(404, "Alert not found")
    return alert


@router.patch("/{alert_id}/status", response_model=AlertResponse)
async def update_status(
    alert_id: str,
    body: AlertStatusUpdate,
    db: AsyncSession = Depends(get_db),
    es: AsyncElasticsearch = Depends(get_es),
):
    alert = await alert_service.update_alert_status(db, es, alert_id, body.status)
    if not alert:
        raise HTTPException(404, "Alert not found")
    return alert


@router.post("/actions/block-ip", response_model=BlockedIPResponse, status_code=201)
async def block_ip(body: BlockIPRequest, db: AsyncSession = Depends(get_db)):
    return await alert_service.block_ip(db, body.ip_address, body.reason, body.alert_id)


@router.get("/actions/blocked-ips", response_model=list[BlockedIPResponse])
async def list_blocked_ips(db: AsyncSession = Depends(get_db)):
    from sqlalchemy import select
    from app.models.alert import BlockedIP
    result = await db.execute(select(BlockedIP).order_by(BlockedIP.blocked_at.desc()))
    return result.scalars().all()


@router.post("/actions/mark-suspicious", response_model=SuspiciousAccountResponse, status_code=201)
async def mark_suspicious(body: MarkSuspiciousRequest, db: AsyncSession = Depends(get_db)):
    return await alert_service.mark_suspicious(db, body.username, body.reason, body.alert_id)


@router.get("/actions/suspicious-accounts", response_model=list[SuspiciousAccountResponse])
async def list_suspicious_accounts(db: AsyncSession = Depends(get_db)):
    from sqlalchemy import select
    from app.models.alert import SuspiciousAccount
    result = await db.execute(
        select(SuspiciousAccount).order_by(SuspiciousAccount.flagged_at.desc())
    )
    return result.scalars().all()


@router.post("/actions/open-ticket", response_model=TicketResponse, status_code=201)
async def open_ticket(body: OpenTicketRequest, db: AsyncSession = Depends(get_db)):
    alert = await alert_service.get_alert(db, body.alert_id)
    if not alert:
        raise HTTPException(404, "Alert not found")
    return await alert_service.open_ticket(db, body.title, body.description, body.severity, body.alert_id)


@router.get("/actions/tickets", response_model=list[TicketResponse])
async def list_tickets(db: AsyncSession = Depends(get_db)):
    from sqlalchemy import select
    from app.models.alert import IncidentTicket
    result = await db.execute(
        select(IncidentTicket).order_by(IncidentTicket.created_at.desc())
    )
    return result.scalars().all()


@router.get("/stats/summary", response_model=StatsResponse)
async def stats(db: AsyncSession = Depends(get_db)):
    return await alert_service.get_stats(db)
