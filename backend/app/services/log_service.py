from datetime import datetime, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from elasticsearch import AsyncElasticsearch

from app.models.security_log import SecurityLog
from app.models.alert import Alert
from app.api.schemas import LogIngestRequest
from app.core.elasticsearch import LOG_INDEX, ALERT_INDEX
from app.detection.rules import run_all_rules


async def ingest_log(
    data: LogIngestRequest, db: AsyncSession, es: AsyncElasticsearch
) -> SecurityLog:
    log = SecurityLog(
        source=data.source,
        event_type=data.event_type,
        username=data.username,
        ip_address=data.ip_address,
        timestamp=data.timestamp or datetime.now(timezone.utc),
        success=data.success,
        country=data.country,
        city=data.city,
        latitude=data.latitude,
        longitude=data.longitude,
        file_path=data.file_path,
        privilege_level=data.privilege_level,
        raw=data.raw,
    )
    db.add(log)
    await db.flush()  # get ID before detection

    # Index in Elasticsearch
    doc = {
        "id": log.id,
        "source": log.source,
        "event_type": log.event_type,
        "username": log.username,
        "ip_address": log.ip_address,
        "timestamp": log.timestamp.isoformat(),
        "success": log.success,
        "country": log.country,
        "city": log.city,
        "file_path": log.file_path,
        "privilege_level": log.privilege_level,
    }
    if log.latitude and log.longitude:
        doc["location"] = {"lat": log.latitude, "lon": log.longitude}

    if es:
        await es.index(index=LOG_INDEX, id=log.id, document=doc)

    # Run detection rules
    alert_data_list = await run_all_rules(log, db)
    for alert_data in alert_data_list:
        alert = Alert(**alert_data)
        db.add(alert)
        await db.flush()
        if es:
            await es.index(
                index=ALERT_INDEX,
                id=alert.id,
                document={
                    "id": alert.id,
                    "rule": alert.rule,
                    "severity": alert.severity,
                    "username": alert.username,
                    "ip_address": alert.ip_address,
                    "description": alert.description,
                    "status": alert.status,
                    "timestamp": alert.timestamp.isoformat(),
                    "log_ids": alert.log_ids,
                },
            )

    await db.commit()
    await db.refresh(log)
    return log


async def search_logs(
    db: AsyncSession,
    es: AsyncElasticsearch | None,
    username: str | None = None,
    ip_address: str | None = None,
    event_type: str | None = None,
    source: str | None = None,
    from_time: datetime | None = None,
    to_time: datetime | None = None,
    size: int = 50,
) -> list[dict]:
    if es:
        must = []
        if username:
            must.append({"term": {"username": username}})
        if ip_address:
            must.append({"term": {"ip_address": ip_address}})
        if event_type:
            must.append({"term": {"event_type": event_type}})
        if source:
            must.append({"term": {"source": source}})
        if from_time or to_time:
            rng: dict = {}
            if from_time:
                rng["gte"] = from_time.isoformat()
            if to_time:
                rng["lte"] = to_time.isoformat()
            must.append({"range": {"timestamp": rng}})
        query = {"bool": {"must": must}} if must else {"match_all": {}}
        resp = await es.search(
            index=LOG_INDEX,
            body={"query": query, "sort": [{"timestamp": "desc"}], "size": size},
        )
        return [hit["_source"] for hit in resp["hits"]["hits"]]

    # DB fallback when Elasticsearch is unavailable
    filters = []
    if username:
        filters.append(SecurityLog.username == username)
    if ip_address:
        filters.append(SecurityLog.ip_address == ip_address)
    if event_type:
        filters.append(SecurityLog.event_type == event_type)
    if source:
        filters.append(SecurityLog.source == source)
    if from_time:
        filters.append(SecurityLog.timestamp >= from_time)
    if to_time:
        filters.append(SecurityLog.timestamp <= to_time)

    q = select(SecurityLog).order_by(SecurityLog.timestamp.desc()).limit(size)
    if filters:
        q = q.where(and_(*filters))
    result = await db.execute(q)
    logs = result.scalars().all()
    return [
        {
            "id": log.id, "source": log.source, "event_type": log.event_type,
            "username": log.username, "ip_address": log.ip_address,
            "timestamp": log.timestamp.isoformat(), "success": log.success,
            "country": log.country, "city": log.city,
            "file_path": log.file_path, "privilege_level": log.privilege_level,
        }
        for log in logs
    ]
