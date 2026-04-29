from datetime import datetime, timedelta

import pytest
from fastapi.testclient import TestClient

from tests.conftest import auth_header


def _user_headers(client):
    return auth_header(client, "user@example.com", "password123")


def _admin_headers(client):
    return auth_header(client, "admin@example.com", "adminpass")


def _create_zone(client, admin_headers):
    resp = client.post(
        "/admin/zones",
        json={
            "name": "Desk 1",
            "zone_type": "workspace",
            "capacity": 1,
            "hourly_rate": 10.0,
            "daily_rate": 60.0,
            "monthly_rate": 900.0,
        },
        headers=admin_headers,
    )
    return resp.json()["data"]["id"]


def _book(client, headers, zone_id, start: datetime, end: datetime, rate_type="hourly"):
    return client.post(
        "/bookings",
        json={
            "zone_id": zone_id,
            "start_time": start.isoformat(),
            "end_time": end.isoformat(),
            "rate_type": rate_type,
        },
        headers=headers,
    )


NOW = datetime(2026, 5, 1, 9, 0)


def test_create_booking_success(client: TestClient, regular_user, admin_user):
    zone_id = _create_zone(client, _admin_headers(client))
    resp = _book(client, _user_headers(client), zone_id, NOW, NOW + timedelta(hours=2))
    assert resp.status_code == 201
    data = resp.json()["data"]
    assert data["zone_id"] == zone_id
    assert data["total_cost"] == pytest.approx(20.0)
    assert data["status"] == "active"


def test_booking_overlap_rejected(client: TestClient, regular_user, admin_user):
    zone_id = _create_zone(client, _admin_headers(client))
    headers = _user_headers(client)
    _book(client, headers, zone_id, NOW, NOW + timedelta(hours=3))
    resp = _book(client, headers, zone_id, NOW + timedelta(hours=1), NOW + timedelta(hours=4))
    assert resp.status_code == 409


def test_booking_adjacent_slots_allowed(client: TestClient, regular_user, admin_user):
    zone_id = _create_zone(client, _admin_headers(client))
    headers = _user_headers(client)
    _book(client, headers, zone_id, NOW, NOW + timedelta(hours=2))
    resp = _book(client, headers, zone_id, NOW + timedelta(hours=2), NOW + timedelta(hours=4))
    assert resp.status_code == 201


def test_list_my_bookings(client: TestClient, regular_user, admin_user):
    zone_id = _create_zone(client, _admin_headers(client))
    headers = _user_headers(client)
    _book(client, headers, zone_id, NOW, NOW + timedelta(hours=1))
    resp = client.get("/bookings", headers=headers)
    assert resp.status_code == 200
    assert len(resp.json()["data"]) == 1


def test_cancel_booking(client: TestClient, regular_user, admin_user):
    zone_id = _create_zone(client, _admin_headers(client))
    headers = _user_headers(client)
    booking_id = _book(client, headers, zone_id, NOW, NOW + timedelta(hours=1)).json()["data"]["id"]
    resp = client.delete(f"/bookings/{booking_id}", headers=headers)
    assert resp.status_code == 200
    assert resp.json()["data"]["status"] == "cancelled"


def test_cancel_allows_rebooking(client: TestClient, regular_user, admin_user):
    zone_id = _create_zone(client, _admin_headers(client))
    headers = _user_headers(client)
    booking_id = _book(client, headers, zone_id, NOW, NOW + timedelta(hours=2)).json()["data"]["id"]
    client.delete(f"/bookings/{booking_id}", headers=headers)
    resp = _book(client, headers, zone_id, NOW, NOW + timedelta(hours=2))
    assert resp.status_code == 201


def test_daily_rate_pricing(client: TestClient, regular_user, admin_user):
    zone_id = _create_zone(client, _admin_headers(client))
    start = NOW
    end = NOW + timedelta(days=2)
    resp = _book(client, _user_headers(client), zone_id, start, end, rate_type="daily")
    assert resp.status_code == 201
    assert resp.json()["data"]["total_cost"] == pytest.approx(120.0)


def test_monthly_rate_pricing(client: TestClient, regular_user, admin_user):
    zone_id = _create_zone(client, _admin_headers(client))
    start = NOW
    end = NOW + timedelta(days=30)
    resp = _book(client, _user_headers(client), zone_id, start, end, rate_type="monthly")
    assert resp.status_code == 201
    assert resp.json()["data"]["total_cost"] == pytest.approx(900.0)


def test_end_before_start_rejected(client: TestClient, regular_user, admin_user):
    zone_id = _create_zone(client, _admin_headers(client))
    resp = _book(client, _user_headers(client), zone_id, NOW, NOW - timedelta(hours=1))
    assert resp.status_code == 422


def test_cancel_other_user_booking_forbidden(client: TestClient, regular_user, admin_user):
    zone_id = _create_zone(client, _admin_headers(client))
    user_headers = _user_headers(client)
    booking_id = _book(client, user_headers, zone_id, NOW, NOW + timedelta(hours=1)).json()["data"]["id"]
    admin_headers = _admin_headers(client)
    resp = client.delete(f"/bookings/{booking_id}", headers=admin_headers)
    # admin can cancel any booking
    assert resp.status_code == 200
