#!/usr/bin/env python3
"""
Simulate realistic security events to populate the dashboard.
Usage: python scripts/simulate_events.py [--api http://localhost:8000]
"""
import argparse
import random
import time
from datetime import datetime, timedelta

import httpx

CITIES = [
    ("New York", "US", 40.7128, -74.0060),
    ("London", "GB", 51.5074, -0.1278),
    ("Tokyo", "JP", 35.6762, 139.6503),
    ("Sydney", "AU", -33.8688, 151.2093),
    ("Moscow", "RU", 55.7558, 37.6173),
    ("São Paulo", "BR", -23.5505, -46.6333),
]
USERS = ["alice", "bob", "charlie", "diana", "eve", "mallory"]
SOURCES = ["auth_service", "file_server", "iam", "vpn_gateway"]
SENSITIVE_FILES = ["/etc/shadow", "/etc/passwd", "/var/secrets/api_key", "/admin/config.yml"]


def random_ip():
    return f"{random.randint(1,254)}.{random.randint(0,254)}.{random.randint(0,254)}.{random.randint(1,254)}"


def ingest(api: str, event: dict):
    resp = httpx.post(f"{api}/api/logs/ingest", json=event, timeout=10)
    if resp.status_code == 201:
        print(f"  ✓ {event['event_type']:30s} user={event.get('username','?'):12s} ip={event.get('ip_address','?')}")
    else:
        print(f"  ✗ {resp.status_code} {resp.text[:80]}")


def scenario_brute_force(api: str):
    print("\n[Scenario] Brute force attack from a single IP")
    ip = random_ip()
    for i in range(7):
        ingest(api, {
            "source": "auth_service",
            "event_type": "failed_login",
            "username": random.choice(USERS),
            "ip_address": ip,
        })
        time.sleep(0.1)


def scenario_impossible_travel(api: str):
    print("\n[Scenario] Impossible travel")
    user = random.choice(USERS)
    city1, city2 = random.sample(CITIES, 2)
    base = datetime.utcnow() - timedelta(minutes=15)
    ingest(api, {
        "source": "auth_service", "event_type": "login", "username": user,
        "ip_address": random_ip(), "success": True,
        "city": city1[0], "country": city1[1], "latitude": city1[2], "longitude": city1[3],
        "timestamp": base.isoformat(),
    })
    ingest(api, {
        "source": "vpn_gateway", "event_type": "login", "username": user,
        "ip_address": random_ip(), "success": True,
        "city": city2[0], "country": city2[1], "latitude": city2[2], "longitude": city2[3],
        "timestamp": (base + timedelta(minutes=5)).isoformat(),
    })


def scenario_privilege_escalation(api: str):
    print("\n[Scenario] Privilege escalation → sensitive file access")
    user = random.choice(USERS)
    base = datetime.utcnow() - timedelta(minutes=10)
    ingest(api, {
        "source": "iam", "event_type": "privilege_change", "username": user,
        "privilege_level": "admin", "timestamp": base.isoformat(),
    })
    ingest(api, {
        "source": "file_server", "event_type": "file_access", "username": user,
        "file_path": random.choice(SENSITIVE_FILES),
        "timestamp": (base + timedelta(minutes=3)).isoformat(),
    })


def scenario_normal_traffic(api: str, n=20):
    print(f"\n[Scenario] Normal login traffic ({n} events)")
    for _ in range(n):
        user = random.choice(USERS)
        city = random.choice(CITIES)
        success = random.random() > 0.15
        ingest(api, {
            "source": random.choice(SOURCES),
            "event_type": "login" if success else "failed_login",
            "username": user,
            "ip_address": random_ip(),
            "success": success,
            "city": city[0], "country": city[1], "latitude": city[2], "longitude": city[3],
        })
        time.sleep(0.05)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--api", default="http://localhost:8000")
    args = parser.parse_args()

    print(f"Simulating events against {args.api}")
    scenario_normal_traffic(args.api)
    scenario_brute_force(args.api)
    scenario_impossible_travel(args.api)
    scenario_privilege_escalation(args.api)
    print("\nDone! Refresh the dashboard to see alerts.")


if __name__ == "__main__":
    main()
