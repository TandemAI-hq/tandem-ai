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


# --- reports -----------------------------------------------------------------

REPORT_COLUMNS = {
    "/api/reports/freelancers": {"freelancer_id", "full_name", "proposals_sent", "projects_won", "projects_completed", "total_earned", "avg_rating"},
    "/api/reports/clients": {"client_id", "client_name", "total_projects", "open_projects", "in_progress_projects", "completed_projects", "cancelled_projects", "total_spent"},
    "/api/reports/payments": {"project_id", "title", "client_name", "freelancer_name", "agreed_amount", "amount_paid", "outstanding_amount", "payment_status"},
    "/api/reports/services": {"service_id", "service_name", "category_name", "project_count", "completed_count", "total_budget", "average_budget", "freelancer_count"},
    "/api/reports/monthly-revenue": {"revenue_month", "payment_count", "total_payments", "platform_revenue"},
}


@pytest.mark.parametrize("path,columns", REPORT_COLUMNS.items())
def test_each_report_returns_its_view_columns(client, path, columns):
    login(client, "manager@aifreelance.test")
    rows = client.get(path).json()
    assert len(rows) >= 6
    assert columns <= set(rows[0])


def test_report_row_counts_and_totals(client):
    login(client, "manager@aifreelance.test")
    assert len(client.get("/api/reports/freelancers").json()) == 10
    assert len(client.get("/api/reports/clients").json()) == 10
    assert len(client.get("/api/reports/payments").json()) == 11
    assert len(client.get("/api/reports/services").json()) == 12
    months = client.get("/api/reports/monthly-revenue").json()
    assert [m["revenue_month"] for m in months] == ["2026-06", "2026-07", "2026-08", "2026-09", "2026-10", "2026-11"]
    assert sum(m["total_payments"] for m in months) == 24700
    assert sum(m["payment_count"] for m in months) == 18


def test_overview_report(client):
    login(client, "manager@aifreelance.test")
    body = client.get("/api/reports/overview").json()
    assert {s["label"]: s["value"] for s in body["stats"]}["Payment volume"] == 24700
    assert {s["label"]: s["value"] for s in body["stats"]}["Platform revenue"] == 2470
    assert {r["status"]: r["count"] for r in body["projects_by_status"]} == {
        "Open": 3, "In Progress": 4, "Completed": 6, "Cancelled": 2,
    }
    assert sum(r["count"] for r in body["projects_by_category"]) == 15
    assert len(body["top_freelancers"]) == 5
    assert body["top_freelancers"][0]["total_earned"] >= body["top_freelancers"][1]["total_earned"]


def test_revenue_report_for_a_date_range(client):
    login(client, "manager@aifreelance.test")
    body = client.get("/api/reports/revenue", params={"date_from": "2026-09-01", "date_to": "2026-09-30"}).json()
    assert (body["payment_count"], body["total_payments"], body["platform_revenue"]) == (5, 7850, 785)
    assert body["by_month"] == [{"month": "2026-09", "total_payments": 7850, "platform_revenue": 785}]

    assert client.get("/api/reports/revenue", params={"date_from": "2026-09-30", "date_to": "2026-09-01"}).status_code == 400
    assert client.get("/api/reports/revenue", params={"date_from": "September", "date_to": "2026-09-01"}).status_code == 400
    assert client.get("/api/reports/revenue", params={"date_from": "2026-02-30", "date_to": "2026-03-01"}).status_code == 400


def test_single_freelancer_report(client):
    login(client, "manager@aifreelance.test")
    body = client.get("/api/reports/freelancers/1").json()
    assert body["freelancer"]["full_name"] == "Nimal Perera"
    assert body["summary"]["projects_completed"] == 1
    assert body["summary"]["total_earned"] == 3600       # 4000 paid minus 10%
    assert len(body["assignments"]) == 1 and len(body["reviews"]) == 1
    assert "password_hash" not in body["freelancer"]
    assert client.get("/api/reports/freelancers/9999").status_code == 404


def test_reports_are_for_managers_and_admins(client):
    for email, expected in (("freelancer1@aifreelance.test", 403), ("client1@aifreelance.test", 403),
                            ("admin@aifreelance.test", 200), ("manager@aifreelance.test", 200)):
        login(client, email)
        assert client.get("/api/reports/overview").status_code == expected
        assert client.get("/api/reports/monthly-revenue").status_code == expected
