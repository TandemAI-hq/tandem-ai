import pytest
from litestar.exceptions import PermissionDeniedException

from app import security
from tests.conftest import fetch_one, login, run_sql


def test_password_hash_round_trip():
    stored = security.hash_password("s3cret-pass")
    assert stored.startswith("scrypt$")
    assert security.verify_password("s3cret-pass", stored)
    assert not security.verify_password("wrong", stored)
    assert not security.verify_password("s3cret-pass", "not-a-real-hash")
    # Each hash gets its own random salt.
    assert security.hash_password("s3cret-pass") != stored


def test_login_with_seed_account_sets_cookie_and_me_returns_role(client):
    response = client.post("/api/auth/login", json={"email": "freelancer1@aifreelance.test", "password": "Password123!"})
    assert response.status_code == 200
    assert "httponly" in response.headers["set-cookie"].lower()
    assert "password_hash" not in response.text

    me = client.get("/api/auth/me")
    assert me.status_code == 200
    body = me.json()
    assert (body["role"], body["freelancer_id"], body["client_id"]) == ("freelancer", 1, None)
    assert body["display_name"] == "Nimal Perera"


def test_me_for_each_role(client):
    assert login(client, "client1@aifreelance.test")["client_id"] == 1
    admin = login(client, "admin@aifreelance.test")
    assert (admin["role"], admin["staff_id"]) == ("admin", 1)
    assert login(client, "manager@aifreelance.test")["role"] == "manager"


def test_wrong_password_is_401(client):
    response = client.post("/api/auth/login", json={"email": "freelancer1@aifreelance.test", "password": "nope"})
    assert response.status_code == 401
    assert client.get("/api/auth/me").status_code == 401


def test_unknown_email_is_401(client):
    response = client.post("/api/auth/login", json={"email": "nobody@example.test", "password": "Password123!"})
    assert response.status_code == 401


def test_me_without_cookie_is_401(client):
    assert client.get("/api/auth/me").status_code == 401


def test_logout_ends_the_session(client):
    login(client, "client1@aifreelance.test")
    assert client.post("/api/auth/logout").status_code == 200
    assert client.get("/api/auth/me").status_code == 401
