import pytest
from datetime import datetime, timedelta


@pytest.mark.asyncio
async def test_ingest_single_log(client):
    resp = await client.post("/api/logs/ingest", json={
        "source": "auth_service",
        "event_type": "login",
        "username": "alice",
        "ip_address": "1.2.3.4",
        "success": True,
        "country": "US",
        "city": "New York",
        "latitude": 40.7128,
        "longitude": -74.0060,
    })
    assert resp.status_code == 201
    data = resp.json()
    assert data["username"] == "alice"
    assert data["event_type"] == "login"
    assert "id" in data


@pytest.mark.asyncio
async def test_ingest_batch(client):
    logs = [
        {"source": "auth_service", "event_type": "failed_login", "username": "bob", "ip_address": "5.6.7.8"},
        {"source": "file_server", "event_type": "file_access", "username": "bob", "file_path": "/etc/passwd"},
    ]
    resp = await client.post("/api/logs/ingest/batch", json={"logs": logs})
    assert resp.status_code == 201
    data = resp.json()
    assert data["ingested"] == 2
    assert len(data["ids"]) == 2


@pytest.mark.asyncio
async def test_brute_force_detection(client):
    """5+ failed logins from same IP should trigger a brute_force alert."""
    for i in range(6):
        resp = await client.post("/api/logs/ingest", json={
            "source": "auth_service",
            "event_type": "failed_login",
            "username": f"user{i}",
            "ip_address": "10.0.0.1",
        })
        assert resp.status_code == 201

    resp = await client.get("/api/alerts?status=open")
    assert resp.status_code == 200
    alerts = resp.json()
    brute_force = [a for a in alerts if a["rule"] == "brute_force"]
    assert len(brute_force) >= 1
    assert brute_force[0]["ip_address"] == "10.0.0.1"
    assert brute_force[0]["severity"] == "high"


@pytest.mark.asyncio
async def test_impossible_travel_detection(client):
    """Login from New York then London within 10 minutes should fire impossible_travel."""
    base_time = datetime.utcnow()

    await client.post("/api/logs/ingest", json={
        "source": "auth_service",
        "event_type": "login",
        "username": "traveler",
        "ip_address": "1.1.1.1",
        "latitude": 40.7128, "longitude": -74.0060,
        "city": "New York", "country": "US",
        "timestamp": base_time.isoformat(),
    })
    await client.post("/api/logs/ingest", json={
        "source": "auth_service",
        "event_type": "login",
        "username": "traveler",
        "ip_address": "2.2.2.2",
        "latitude": 51.5074, "longitude": -0.1278,
        "city": "London", "country": "GB",
        "timestamp": (base_time + timedelta(minutes=10)).isoformat(),
    })

    resp = await client.get("/api/alerts?status=open")
    alerts = resp.json()
    travel_alerts = [a for a in alerts if a["rule"] == "impossible_travel"]
    assert len(travel_alerts) >= 1
    assert travel_alerts[0]["severity"] == "critical"


@pytest.mark.asyncio
async def test_sensitive_file_after_escalation(client):
    base_time = datetime.utcnow()
    await client.post("/api/logs/ingest", json={
        "source": "iam",
        "event_type": "privilege_change",
        "username": "mallory",
        "privilege_level": "admin",
        "timestamp": base_time.isoformat(),
    })
    await client.post("/api/logs/ingest", json={
        "source": "file_server",
        "event_type": "file_access",
        "username": "mallory",
        "file_path": "/etc/shadow",
        "timestamp": (base_time + timedelta(minutes=5)).isoformat(),
    })

    resp = await client.get("/api/alerts?status=open")
    alerts = resp.json()
    esc_alerts = [a for a in alerts if a["rule"] == "sensitive_file_after_escalation"]
    assert len(esc_alerts) >= 1


@pytest.mark.asyncio
async def test_health(client):
    resp = await client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"
