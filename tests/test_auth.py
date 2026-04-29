import pytest
from fastapi.testclient import TestClient


def test_register_success(client: TestClient):
    resp = client.post(
        "/auth/register",
        json={"email": "new@example.com", "password": "secret", "full_name": "New User"},
    )
    assert resp.status_code == 201
    data = resp.json()["data"]
    assert data["email"] == "new@example.com"
    assert data["is_admin"] is False


def test_register_duplicate_email(client: TestClient, regular_user):
    resp = client.post(
        "/auth/register",
        json={"email": "user@example.com", "password": "pass", "full_name": "Dup"},
    )
    assert resp.status_code == 409


def test_login_success(client: TestClient, regular_user):
    resp = client.post("/auth/login", json={"email": "user@example.com", "password": "password123"})
    assert resp.status_code == 200
    assert "access_token" in resp.json()["data"]


def test_login_wrong_password(client: TestClient, regular_user):
    resp = client.post("/auth/login", json={"email": "user@example.com", "password": "wrong"})
    assert resp.status_code == 401


def test_login_unknown_email(client: TestClient):
    resp = client.post("/auth/login", json={"email": "nobody@example.com", "password": "pass"})
    assert resp.status_code == 401
