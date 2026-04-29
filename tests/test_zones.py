import pytest
from fastapi.testclient import TestClient

from tests.conftest import auth_header


def _admin_headers(client: TestClient):
    return auth_header(client, "admin@example.com", "adminpass")


def _user_headers(client: TestClient):
    return auth_header(client, "user@example.com", "password123")


def _create_zone(client: TestClient, headers: dict, **kwargs):
    payload = {
        "name": "Open Space",
        "zone_type": "workspace",
        "capacity": 10,
        "hourly_rate": 5.0,
        "daily_rate": 30.0,
        "monthly_rate": 500.0,
        **kwargs,
    }
    return client.post("/admin/zones", json=payload, headers=headers)


def test_list_zones_requires_auth(client: TestClient):
    resp = client.get("/zones")
    assert resp.status_code == 403


def test_list_zones_empty(client: TestClient, regular_user):
    headers = _user_headers(client)
    resp = client.get("/zones", headers=headers)
    assert resp.status_code == 200
    assert resp.json()["data"] == []


def test_list_zones_with_data(client: TestClient, regular_user, admin_user):
    admin_headers = _admin_headers(client)
    _create_zone(client, admin_headers)
    _create_zone(client, admin_headers, name="Board Room", zone_type="meeting_room", capacity=8)

    user_headers = _user_headers(client)
    resp = client.get("/zones", headers=user_headers)
    assert resp.status_code == 200
    assert len(resp.json()["data"]) == 2


def test_filter_by_zone_type(client: TestClient, regular_user, admin_user):
    admin_headers = _admin_headers(client)
    _create_zone(client, admin_headers)
    _create_zone(client, admin_headers, name="Board Room", zone_type="meeting_room")

    user_headers = _user_headers(client)
    resp = client.get("/zones?zone_type=meeting_room", headers=user_headers)
    assert len(resp.json()["data"]) == 1
    assert resp.json()["data"][0]["zone_type"] == "meeting_room"


def test_get_zone_not_found(client: TestClient, regular_user):
    headers = _user_headers(client)
    resp = client.get("/zones/999", headers=headers)
    assert resp.status_code == 404
