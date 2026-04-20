import pytest


async def _create_alert(client) -> str:
    """Trigger a brute force to get a real alert ID."""
    for i in range(6):
        await client.post("/api/logs/ingest", json={
            "source": "auth_service",
            "event_type": "failed_login",
            "username": f"victim{i}",
            "ip_address": "99.99.99.99",
        })
    resp = await client.get("/api/alerts?status=open")
    alerts = resp.json()
    bf = [a for a in alerts if a["rule"] == "brute_force"]
    return bf[0]["id"]


@pytest.mark.asyncio
async def test_block_ip(client):
    resp = await client.post("/api/alerts/actions/block-ip", json={
        "ip_address": "99.99.99.99",
        "reason": "repeated brute force",
    })
    assert resp.status_code == 201
    data = resp.json()
    assert data["ip_address"] == "99.99.99.99"

    # List should include it
    resp2 = await client.get("/api/alerts/actions/blocked-ips")
    ips = [e["ip_address"] for e in resp2.json()]
    assert "99.99.99.99" in ips


@pytest.mark.asyncio
async def test_mark_suspicious(client):
    resp = await client.post("/api/alerts/actions/mark-suspicious", json={
        "username": "mallory",
        "reason": "impossible travel",
    })
    assert resp.status_code == 201
    assert resp.json()["username"] == "mallory"


@pytest.mark.asyncio
async def test_open_ticket(client):
    alert_id = await _create_alert(client)
    resp = await client.post("/api/alerts/actions/open-ticket", json={
        "title": "Brute force from 99.99.99.99",
        "description": "Investigate and block.",
        "severity": "high",
        "alert_id": alert_id,
    })
    assert resp.status_code == 201
    ticket = resp.json()
    assert ticket["alert_id"] == alert_id
    assert ticket["severity"] == "high"


@pytest.mark.asyncio
async def test_update_alert_status(client):
    alert_id = await _create_alert(client)
    resp = await client.patch(f"/api/alerts/{alert_id}/status", json={"status": "investigating"})
    assert resp.status_code == 200
    assert resp.json()["status"] == "investigating"


@pytest.mark.asyncio
async def test_stats(client):
    resp = await client.get("/api/alerts/stats/summary")
    assert resp.status_code == 200
    data = resp.json()
    assert "total_logs" in data
    assert "open_alerts" in data
