from elasticsearch import AsyncElasticsearch
from app.core.config import settings

es_client: AsyncElasticsearch | None = None

LOG_INDEX = "security-logs"
ALERT_INDEX = "security-alerts"


async def get_es() -> AsyncElasticsearch:
    return es_client


async def init_es():
    global es_client
    client = AsyncElasticsearch(settings.elasticsearch_url, request_timeout=3)
    try:
        await client.info()
        for index, mapping in [
            (LOG_INDEX, _log_mapping()),
            (ALERT_INDEX, _alert_mapping()),
        ]:
            if not await client.indices.exists(index=index):
                await client.indices.create(index=index, body=mapping)
        es_client = client
        print("Elasticsearch connected.")
    except Exception:
        print("Elasticsearch unavailable — search will fall back to database.")
        await client.close()


async def close_es():
    if es_client:
        await es_client.close()


def _log_mapping():
    return {
        "mappings": {
            "properties": {
                "id": {"type": "keyword"},
                "source": {"type": "keyword"},
                "event_type": {"type": "keyword"},
                "username": {"type": "keyword"},
                "ip_address": {"type": "ip"},
                "timestamp": {"type": "date"},
                "success": {"type": "boolean"},
                "location": {"type": "geo_point"},
                "country": {"type": "keyword"},
                "city": {"type": "keyword"},
                "file_path": {"type": "keyword"},
                "privilege_level": {"type": "keyword"},
                "raw": {"type": "object", "enabled": False},
            }
        }
    }


def _alert_mapping():
    return {
        "mappings": {
            "properties": {
                "id": {"type": "keyword"},
                "rule": {"type": "keyword"},
                "severity": {"type": "keyword"},
                "username": {"type": "keyword"},
                "ip_address": {"type": "ip"},
                "timestamp": {"type": "date"},
                "status": {"type": "keyword"},
                "description": {"type": "text"},
                "log_ids": {"type": "keyword"},
            }
        }
    }
