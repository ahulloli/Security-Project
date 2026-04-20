from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from elasticsearch import AsyncElasticsearch

from app.core.database import get_db
from app.core.elasticsearch import get_es
from app.api.schemas import LogIngestRequest, LogBatchRequest, LogResponse, LogSearchParams
from app.services.log_service import ingest_log, search_logs

router = APIRouter(prefix="/api/logs", tags=["logs"])


@router.post("/ingest", response_model=LogResponse, status_code=201)
async def ingest_single(
    body: LogIngestRequest,
    db: AsyncSession = Depends(get_db),
    es: AsyncElasticsearch = Depends(get_es),
):
    return await ingest_log(body, db, es)


@router.post("/ingest/batch", status_code=201)
async def ingest_batch(
    body: LogBatchRequest,
    db: AsyncSession = Depends(get_db),
    es: AsyncElasticsearch = Depends(get_es),
):
    results = []
    for entry in body.logs:
        log = await ingest_log(entry, db, es)
        results.append(log.id)
    return {"ingested": len(results), "ids": results}


@router.post("/search")
async def search(
    params: LogSearchParams,
    es: AsyncElasticsearch = Depends(get_es),
    db: AsyncSession = Depends(get_db),
):
    hits = await search_logs(
        db, es,
        username=params.username,
        ip_address=params.ip_address,
        event_type=params.event_type,
        source=params.source,
        from_time=params.from_time,
        to_time=params.to_time,
        size=params.size,
    )
    return {"results": hits, "count": len(hits)}
