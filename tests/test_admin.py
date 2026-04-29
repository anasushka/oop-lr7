import pytest
from fastapi.testclient import TestClient

from tests.conftest import auth_header


def _admin_headers(client):
    return auth_header(client, "admin@example.com", "adminpass")


def _user_headers(client):
    return auth_header(client, "user@example.com", "password123")


ZONE_PAYLOAD = {
    "name": "Private Office",
    "zone_type": "office",
    "capacity": 4,
    "hourly_rate": 20.0,
    "daily_rate": 120.0,
    "monthly_rate": 2000.0,
}


def test_add_zone_as_admin(client: TestClient, admin_user):
    resp = client.post("/admin/zones", json=ZONE_PAYLOAD, headers=_admin_headers(client))
    assert resp.status_code == 201
    data = resp.json()["data"]
    assert data["name"] == "Private Office"
    assert data["zone_type"] == "office"


def test_add_zone_as_regular_user_forbidden(client: TestClient, regular_user):
    resp = client.post("/admin/zones", json=ZONE_PAYLOAD, headers=_user_headers(client))
    assert resp.status_code == 403


def test_add_zone_invalid_capacity(client: TestClient, admin_user):
    payload = {**ZONE_PAYLOAD, "capacity": 0}
    resp = client.post("/admin/zones", json=payload, headers=_admin_headers(client))
    assert resp.status_code == 422


def test_get_occupancy(client: TestClient, admin_user):
    admin_headers = _admin_headers(client)
    client.post("/admin/zones", json=ZONE_PAYLOAD, headers=admin_headers)
    resp = client.get("/admin/occupancy", headers=admin_headers)
    assert resp.status_code == 200
    items = resp.json()["data"]
    assert len(items) == 1
    assert items[0]["total_bookings"] == 0
    assert items[0]["active_bookings"] == 0


def test_get_occupancy_forbidden_for_user(client: TestClient, regular_user):
    resp = client.get("/admin/occupancy", headers=_user_headers(client))
    assert resp.status_code == 403
