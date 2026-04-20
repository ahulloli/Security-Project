from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from elasticsearch import AsyncElasticsearch

from app.models.alert import Alert, BlockedIP, SuspiciousAccount, IncidentTicket
from app.core.elasticsearch import ALERT_INDEX


async def list_alerts(db: AsyncSession, status: str | None = None, limit: int = 100) -> list[Alert]:
    q = select(Alert).order_by(Alert.timestamp.desc()).limit(limit)
    if status:
        q = q.where(Alert.status == status)
    result = await db.execute(q)
    return result.scalars().all()


async def get_alert(db: AsyncSession, alert_id: str) -> Alert | None:
    result = await db.execute(select(Alert).where(Alert.id == alert_id))
    return result.scalars().first()


async def update_alert_status(
    db: AsyncSession, es: AsyncElasticsearch, alert_id: str, status: str
) -> Alert | None:
    alert = await get_alert(db, alert_id)
    if not alert:
        return None
    alert.status = status
    if status == "resolved":
        alert.resolved_at = datetime.utcnow()
    await db.commit()
    await db.refresh(alert)
    await es.update(index=ALERT_INDEX, id=alert_id, doc={"status": status})
    return alert


async def block_ip(
    db: AsyncSession, ip_address: str, reason: str, alert_id: str | None
) -> BlockedIP:
    existing = await db.get(BlockedIP, ip_address)
    if existing:
        return existing
    entry = BlockedIP(ip_address=ip_address, reason=reason, alert_id=alert_id)
    db.add(entry)
    if alert_id:
        await _append_response_action(db, alert_id, {"action": "block_ip", "ip": ip_address})
    await db.commit()
    await db.refresh(entry)
    return entry


async def mark_suspicious(
    db: AsyncSession, username: str, reason: str, alert_id: str | None
) -> SuspiciousAccount:
    existing = await db.get(SuspiciousAccount, username)
    if existing:
        return existing
    entry = SuspiciousAccount(username=username, reason=reason, alert_id=alert_id)
    db.add(entry)
    if alert_id:
        await _append_response_action(db, alert_id, {"action": "mark_suspicious", "username": username})
    await db.commit()
    await db.refresh(entry)
    return entry


async def open_ticket(
    db: AsyncSession, title: str, description: str, severity: str, alert_id: str
) -> IncidentTicket:
    ticket = IncidentTicket(
        title=title, description=description, severity=severity, alert_id=alert_id
    )
    db.add(ticket)
    await _append_response_action(db, alert_id, {"action": "open_ticket", "ticket_id": ticket.id})
    await db.commit()
    await db.refresh(ticket)
    return ticket


async def get_stats(db: AsyncSession) -> dict:
    from app.models.security_log import SecurityLog

    total_logs = (await db.execute(select(func.count(SecurityLog.id)))).scalar_one()
    total_alerts = (await db.execute(select(func.count(Alert.id)))).scalar_one()
    open_alerts = (
        await db.execute(select(func.count(Alert.id)).where(Alert.status == "open"))
    ).scalar_one()
    blocked_ips = (await db.execute(select(func.count(BlockedIP.ip_address)))).scalar_one()
    suspicious_accounts = (
        await db.execute(select(func.count(SuspiciousAccount.username)))
    ).scalar_one()

    alerts = (await db.execute(select(Alert))).scalars().all()
    by_severity: dict[str, int] = {}
    by_rule: dict[str, int] = {}
    for a in alerts:
        by_severity[a.severity] = by_severity.get(a.severity, 0) + 1
        by_rule[a.rule] = by_rule.get(a.rule, 0) + 1

    return {
        "total_logs": total_logs,
        "total_alerts": total_alerts,
        "open_alerts": open_alerts,
        "blocked_ips": blocked_ips,
        "suspicious_accounts": suspicious_accounts,
        "alerts_by_severity": by_severity,
        "alerts_by_rule": by_rule,
        "recent_events_per_hour": [],
    }


async def _append_response_action(db: AsyncSession, alert_id: str, action: dict):
    alert = await db.get(Alert, alert_id)
    if alert:
        actions = list(alert.response_actions or [])
        actions.append({**action, "at": datetime.utcnow().isoformat()})
        alert.response_actions = actions
