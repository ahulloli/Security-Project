"""
Detection rules that fire on every ingested log.
Each rule returns an Alert dict or None.
"""
from datetime import datetime, timedelta, timezone
from math import radians, sin, cos, sqrt, atan2
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.security_log import SecurityLog
from app.models.alert import Alert
from app.core.config import settings


def _haversine_km(lat1, lon1, lat2, lon2) -> float:
    R = 6371.0
    phi1, phi2 = radians(lat1), radians(lat2)
    dphi = radians(lat2 - lat1)
    dlambda = radians(lon2 - lon1)
    a = sin(dphi / 2) ** 2 + cos(phi1) * cos(phi2) * sin(dlambda / 2) ** 2
    return R * 2 * atan2(sqrt(a), sqrt(1 - a))


async def run_all_rules(log: SecurityLog, db: AsyncSession) -> list[dict]:
    results = []
    for rule_fn in [
        _rule_brute_force,
        _rule_impossible_travel,
        _rule_sensitive_file_after_escalation,
    ]:
        alert_data = await rule_fn(log, db)
        if alert_data:
            results.append(alert_data)
    return results


async def _rule_brute_force(log: SecurityLog, db: AsyncSession) -> dict | None:
    if log.event_type != "failed_login" or not log.ip_address:
        return None

    window_start = datetime.now(timezone.utc) - timedelta(seconds=settings.failed_login_window_seconds)
    result = await db.execute(
        select(func.count(SecurityLog.id))
        .where(
            SecurityLog.event_type == "failed_login",
            SecurityLog.ip_address == log.ip_address,
            SecurityLog.timestamp >= window_start,
        )
    )
    count = result.scalar_one()

    if count >= settings.failed_login_threshold:
        # Don't re-fire if we already have an open alert for this IP in the last hour
        recent = await db.execute(
            select(Alert)
            .where(
                Alert.rule == "brute_force",
                Alert.ip_address == log.ip_address,
                Alert.status == "open",
                Alert.timestamp >= datetime.now(timezone.utc) - timedelta(hours=1),
            )
        )
        if recent.scalars().first():
            return None

        return {
            "rule": "brute_force",
            "severity": "high",
            "username": log.username,
            "ip_address": log.ip_address,
            "description": (
                f"{count} failed login attempts from {log.ip_address} "
                f"in the last {settings.failed_login_window_seconds // 60} minutes."
            ),
            "log_ids": [log.id],
        }
    return None


async def _rule_impossible_travel(log: SecurityLog, db: AsyncSession) -> dict | None:
    if not log.username or not log.latitude or not log.longitude:
        return None
    if log.event_type not in ("login", "failed_login"):
        return None

    # Find the most recent login from a different location for the same user
    result = await db.execute(
        select(SecurityLog)
        .where(
            SecurityLog.username == log.username,
            SecurityLog.event_type.in_(["login", "failed_login"]),
            SecurityLog.id != log.id,
            SecurityLog.latitude.isnot(None),
            SecurityLog.longitude.isnot(None),
            SecurityLog.timestamp < log.timestamp,
        )
        .order_by(SecurityLog.timestamp.desc())
        .limit(1)
    )
    prev = result.scalars().first()
    if not prev:
        return None

    distance_km = _haversine_km(prev.latitude, prev.longitude, log.latitude, log.longitude)
    time_diff_h = max((log.timestamp - prev.timestamp).total_seconds() / 3600, 0.001)
    speed_kmh = distance_km / time_diff_h

    if speed_kmh > settings.impossible_travel_min_speed_kmh and distance_km > 100:
        return {
            "rule": "impossible_travel",
            "severity": "critical",
            "username": log.username,
            "ip_address": log.ip_address,
            "description": (
                f"Impossible travel detected for {log.username}: "
                f"{prev.city or prev.country} → {log.city or log.country} "
                f"({distance_km:.0f} km in {time_diff_h:.1f}h, ~{speed_kmh:.0f} km/h)."
            ),
            "log_ids": [prev.id, log.id],
        }
    return None


async def _rule_sensitive_file_after_escalation(log: SecurityLog, db: AsyncSession) -> dict | None:
    if log.event_type != "file_access" or not log.username or not log.file_path:
        return None

    sensitive_prefixes = ["/etc/shadow", "/etc/passwd", "/var/secrets", "/admin/", "/root/"]
    if not any(log.file_path.startswith(p) for p in sensitive_prefixes):
        return None

    # Check if this user had a privilege escalation in the last 30 minutes
    window_start = datetime.now(timezone.utc) - timedelta(minutes=30)
    result = await db.execute(
        select(SecurityLog)
        .where(
            SecurityLog.username == log.username,
            SecurityLog.event_type == "privilege_change",
            SecurityLog.timestamp >= window_start,
        )
        .order_by(SecurityLog.timestamp.desc())
        .limit(1)
    )
    escalation = result.scalars().first()
    if not escalation:
        return None

    return {
        "rule": "sensitive_file_after_escalation",
        "severity": "critical",
        "username": log.username,
        "ip_address": log.ip_address,
        "description": (
            f"{log.username} accessed sensitive file '{log.file_path}' "
            f"within 30 minutes of a privilege escalation event."
        ),
        "log_ids": [escalation.id, log.id],
    }
