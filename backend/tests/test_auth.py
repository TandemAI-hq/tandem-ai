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


def test_login_email_is_case_insensitive(client):
    assert login(client, "Client1@AIFreelance.test")["role"] == "client"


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


def test_register_freelancer_creates_account_and_profile(client):
    response = client.post("/api/auth/register", json={
        "role": "freelancer", "email": "New.Person@example.test", "password": "longenough1",
        "full_name": "New Person", "country": "Sri Lanka",
    })
    assert response.status_code == 201, response.text
    body = response.json()
    assert body["role"] == "freelancer" and body["freelancer_id"] > 10
    # Registering also logs the new user in.
    assert client.get("/api/auth/me").json()["email"] == "new.person@example.test"
    row = fetch_one(client, "SELECT full_name FROM Freelancer WHERE freelancer_id = ?", (body["freelancer_id"],))
    assert row["full_name"] == "New Person"


def test_register_client_organisation(client):
    response = client.post("/api/auth/register", json={
        "role": "client", "email": "org@example.test", "password": "longenough1",
        "full_name": "Pat Lee", "organisation_name": "Acme AI", "country": "UK",
    })
    assert response.status_code == 201, response.text
    row = fetch_one(client, "SELECT * FROM Client WHERE client_id = ?", (response.json()["client_id"],))
    assert (row["contact_name"], row["organisation_name"], row["client_type"]) == ("Pat Lee", "Acme AI", "Organisation")


def test_register_duplicate_email_is_400(client):
    response = client.post("/api/auth/register", json={
        "role": "client", "email": "client1@aifreelance.test", "password": "longenough1", "full_name": "Dup",
    })
    assert response.status_code == 400
    assert "already exists" in response.json()["detail"]
    assert fetch_one(client, "SELECT COUNT(*) AS n FROM Client")["n"] == 10


@pytest.mark.parametrize("role", ["admin", "manager"])
def test_register_as_staff_is_rejected(client, role):
    response = client.post("/api/auth/register", json={
        "role": role, "email": "sneaky@example.test", "password": "longenough1", "full_name": "Sneaky",
    })
    assert response.status_code == 400
    assert fetch_one(client, "SELECT COUNT(*) AS n FROM UserAccount WHERE email = 'sneaky@example.test'")["n"] == 0


@pytest.mark.parametrize("change", [{"password": "short"}, {"email": "not-an-email"}, {"full_name": "  "}])
def test_register_with_invalid_details_is_400(client, change):
    body = {"role": "client", "email": "ok@example.test", "password": "longenough1", "full_name": "Ok Name"}
    response = client.post("/api/auth/register", json={**body, **change})
    assert response.status_code == 400
    assert fetch_one(client, "SELECT COUNT(*) AS n FROM UserAccount")["n"] == 22


def test_me_without_cookie_is_401(client):
    assert client.get("/api/auth/me").status_code == 401


def test_logout_ends_the_session(client):
    login(client, "client1@aifreelance.test")
    assert client.post("/api/auth/logout").status_code == 200
    assert client.get("/api/auth/me").status_code == 401


def test_deactivated_account_cannot_log_in(client):
    run_sql(client, "UPDATE UserAccount SET is_active = 0 WHERE email = 'client2@aifreelance.test'")
    response = client.post("/api/auth/login", json={"email": "client2@aifreelance.test", "password": "Password123!"})
    assert response.status_code == 401
    assert "deactivated" in response.json()["detail"]


def test_deactivated_account_session_stops_working(client):
    login(client, "client2@aifreelance.test")
    assert client.get("/api/auth/me").status_code == 200
    run_sql(client, "UPDATE UserAccount SET is_active = 0 WHERE email = 'client2@aifreelance.test'")
    assert client.get("/api/auth/me").status_code == 401


def test_role_guard_blocks_wrong_role():
    class FakeConnection:
        user = security.CurrentUser(
            account_id=1, email="f@example.test", role="freelancer",
            freelancer_id=1, client_id=None, staff_id=None, display_name="F",
        )

    guard = security.require_roles("admin", "manager")
    with pytest.raises(PermissionDeniedException):
        guard(FakeConnection(), None)

    security.require_roles("freelancer")(FakeConnection(), None)  # allowed: no exception
