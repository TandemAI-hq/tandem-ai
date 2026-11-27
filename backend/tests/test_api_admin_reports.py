import pytest

from tests.conftest import fetch_one, login

# --- accounts ----------------------------------------------------------------

def test_admin_lists_and_filters_accounts(client):
    login(client, "admin@aifreelance.test")
    accounts = client.get("/api/admin/accounts").json()
    assert len(accounts) == 22
    assert {"account_id", "email", "role", "is_active", "display_name", "created_at"} <= set(accounts[0])
    assert "password_hash" not in accounts[0]
    assert len(client.get("/api/admin/accounts", params={"role": "freelancer"}).json()) == 10
    assert [a["email"] for a in client.get("/api/admin/accounts", params={"q": "client10"}).json()] == ["client10@aifreelance.test"]
    assert [a["display_name"] for a in client.get("/api/admin/accounts", params={"q": "TANAKA"}).json()] == ["Mei Tanaka"]


def test_admin_deactivates_and_reactivates_account(client):
    login(client, "admin@aifreelance.test")
    off = client.put("/api/admin/accounts/12/active", json={"is_active": False})
    assert off.status_code == 200 and off.json()["is_active"] == 0

    assert client.post("/api/auth/login", json={"email": "client2@aifreelance.test", "password": "Password123!"}).status_code == 401

    login(client, "admin@aifreelance.test")
    assert client.put("/api/admin/accounts/12/active", json={"is_active": True}).json()["is_active"] == 1
    login(client, "client2@aifreelance.test")


def test_admin_cannot_deactivate_themselves(client):
    login(client, "admin@aifreelance.test")
    response = client.put("/api/admin/accounts/21/active", json={"is_active": False})
    assert response.status_code == 400
    assert fetch_one(client, "SELECT is_active FROM UserAccount WHERE account_id = 21")["is_active"] == 1
    assert client.put("/api/admin/accounts/9999/active", json={"is_active": False}).status_code == 404


def test_admin_routes_block_other_roles(client):
    for email in ("freelancer1@aifreelance.test", "client1@aifreelance.test", "manager@aifreelance.test"):
        login(client, email)
        assert client.get("/api/admin/accounts").status_code == 403
        assert client.put("/api/admin/accounts/12/active", json={"is_active": False}).status_code == 403
        assert client.get("/api/admin/proposals").status_code == 403
    assert fetch_one(client, "SELECT is_active FROM UserAccount WHERE account_id = 12")["is_active"] == 1


def test_admin_monitors_projects_and_proposals(client):
    login(client, "admin@aifreelance.test")
    projects = client.get("/api/admin/projects").json()
    assert len(projects) == 15
    assert {"title", "status", "client_name", "freelancer_name", "payment_status"} <= set(projects[0])
    unassigned = next(p for p in projects if p["project_id"] == 9)
    assert unassigned["freelancer_name"] is None

    proposals = client.get("/api/admin/proposals").json()
    assert len(proposals) == 36
    assert {"title", "freelancer_name", "client_name", "bid_amount", "status"} <= set(proposals[0])
    assert len(client.get("/api/admin/proposals", params={"status": "Pending"}).json()) == 7
