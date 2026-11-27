from tests.conftest import fetch_one, login

NEW_PROJECT = {
    "title": "Fraud detection model", "description": "Flag suspicious card transactions.",
    "service_id": 1, "budget": 2500, "deadline": "2099-06-30", "skill_ids": [1, 2],
}


def _post_project(client, email="client1@aifreelance.test", **changes):
    login(client, email)
    return client.post("/api/projects", json={**NEW_PROJECT, **changes})


def _propose(client, project_id, email, bid=2400):
    login(client, email)
    return client.post(f"/api/projects/{project_id}/proposals",
                       json={"bid_amount": bid, "estimated_days": 30, "cover_letter": "I can help"})


# --- the main flow -----------------------------------------------------------

def test_full_flow_post_propose_accept(client):
    posted = _post_project(client)
    assert posted.status_code == 201, posted.text
    project_id = posted.json()["project_id"]

    first = _propose(client, project_id, "freelancer1@aifreelance.test", 2400)
    second = _propose(client, project_id, "freelancer8@aifreelance.test", 2300)
    assert first.status_code == 201 and second.status_code == 201

    login(client, "client1@aifreelance.test")
    proposals = client.get(f"/api/projects/{project_id}/proposals").json()
    assert {p["freelancer_name"] for p in proposals} == {"Nimal Perera", "Sara Lindqvist"}
    assert all(p["status"] == "Pending" for p in proposals)

    accepted = client.post(f"/api/proposals/{second.json()['proposal_id']}/accept")
    assert accepted.status_code == 200, accepted.text
    assert accepted.json()["assignment_id"] > 0

    detail = client.get(f"/api/projects/{project_id}").json()
    assert detail["status"] == "In Progress"
    assert detail["assignment"]["freelancer_name"] == "Sara Lindqvist"
    assert (detail["assignment"]["agreed_amount"], detail["assignment"]["platform_fee"]) == (2300, 230)
    assert detail["assignment"]["payment_status"] == "Unpaid"

    statuses = {p["freelancer_name"]: p["status"] for p in client.get(f"/api/projects/{project_id}/proposals").json()}
    assert statuses == {"Nimal Perera": "Rejected", "Sara Lindqvist": "Accepted"}


def test_unknown_project_is_404(client):
    login(client, "client1@aifreelance.test")
    assert client.get("/api/projects/9999").status_code == 404
    assert client.get("/api/projects/9999/proposals").status_code == 404
    assert client.post("/api/projects/9999/complete").status_code == 404
    assert client.post("/api/proposals/9999/accept").status_code == 404
    login(client, "freelancer1@aifreelance.test")
    assert _propose(client, 9999, "freelancer1@aifreelance.test").status_code == 404


def test_project_list_needs_login(client):
    assert client.get("/api/projects").status_code == 401


# --- posting -----------------------------------------------------------------

def test_post_project_without_skills_is_400(client):
    before = fetch_one(client, "SELECT COUNT(*) AS n FROM Project")["n"]
    response = _post_project(client, skill_ids=[])
    assert response.status_code == 400
    assert "at least one skill" in response.json()["detail"]
    assert _post_project(client, skill_ids=[1, 9999]).status_code == 400
    assert _post_project(client, service_id=9999).status_code == 400
    assert _post_project(client, deadline="2020-01-01").status_code == 400
    assert _post_project(client, budget=-1).status_code == 400
    assert fetch_one(client, "SELECT COUNT(*) AS n FROM Project")["n"] == before


def test_only_clients_post_projects(client):
    login(client, "freelancer1@aifreelance.test")
    assert client.post("/api/projects", json=NEW_PROJECT).status_code == 403


# --- proposals ---------------------------------------------------------------

def test_only_freelancers_submit_proposals(client):
    login(client, "client2@aifreelance.test")
    response = client.post("/api/projects/9/proposals", json={"bid_amount": 1, "estimated_days": 1, "cover_letter": ""})
    assert response.status_code == 403


def test_other_client_cannot_see_proposals(client):
    login(client, "client2@aifreelance.test")
    assert client.get("/api/projects/9/proposals").status_code == 403
    login(client, "freelancer2@aifreelance.test")
    assert client.get("/api/projects/9/proposals").status_code == 403
    login(client, "admin@aifreelance.test")
    assert len(client.get("/api/projects/9/proposals").json()) == 3


def test_other_client_cannot_accept_proposal(client):
    login(client, "client2@aifreelance.test")
    assert client.post("/api/proposals/21/accept").status_code == 403
    assert fetch_one(client, "SELECT status FROM Proposal WHERE proposal_id = 21")["status"] == "Pending"
    assert fetch_one(client, "SELECT status FROM Project WHERE project_id = 9")["status"] == "Open"


def test_other_freelancer_cannot_withdraw_proposal(client):
    login(client, "freelancer10@aifreelance.test")
    assert client.post("/api/proposals/21/withdraw").status_code == 403       # proposal 21 belongs to freelancer 2
    assert fetch_one(client, "SELECT status FROM Proposal WHERE proposal_id = 21")["status"] == "Pending"

    login(client, "freelancer2@aifreelance.test")
    withdrawn = client.post("/api/proposals/21/withdraw")
    assert withdrawn.status_code == 200 and withdrawn.json()["status"] == "Withdrawn"


def test_my_proposals(client):
    login(client, "freelancer7@aifreelance.test")
    mine = client.get("/api/proposals/mine").json()
    assert {p["project_id"] for p in mine} == {5, 7, 9, 10, 12}
    assert {"title", "project_status", "client_name", "bid_amount", "status"} <= set(mine[0])


# --- completing, cancelling, matching ---------------------------------------

def test_owner_completes_and_cancels(client):
    login(client, "client6@aifreelance.test")
    done = client.post("/api/projects/5/complete")
    assert done.status_code == 200 and done.json()["status"] == "Completed"
    assert client.post("/api/projects/5/cancel").status_code == 400

    login(client, "client4@aifreelance.test")
    cancelled = client.post("/api/projects/10/cancel")
    assert cancelled.status_code == 200 and cancelled.json()["status"] == "Cancelled"
    assert fetch_one(client, "SELECT COUNT(*) AS n FROM Proposal WHERE project_id = 10 AND status = 'Pending'")["n"] == 0


def test_other_client_cannot_complete_or_cancel(client):
    login(client, "client2@aifreelance.test")
    assert client.post("/api/projects/5/complete").status_code == 403
    assert client.post("/api/projects/10/cancel").status_code == 403
    login(client, "freelancer2@aifreelance.test")
    assert client.post("/api/projects/5/complete").status_code == 403
    assert fetch_one(client, "SELECT status FROM Project WHERE project_id = 5")["status"] == "In Progress"


def test_admin_can_cancel_in_progress_project(client):
    login(client, "client8@aifreelance.test")
    assert client.post("/api/projects/6/cancel").status_code == 400     # the client may not, once in progress
    login(client, "admin@aifreelance.test")
    assert client.post("/api/projects/6/cancel").json()["status"] == "Cancelled"


def test_matches_for_owner_only(client):
    login(client, "client1@aifreelance.test")
    matches = client.get("/api/projects/9/matches").json()
    # Project 9 needs skills 7 and 8: freelancer 2 has both and so does freelancer 10.
    assert [(m["freelancer_id"], m["matched_skills"]) for m in matches] == [(2, 2), (10, 2), (7, 1)]
    assert [m["has_proposed"] for m in matches] == [True, True, True]
    assert matches[0]["required_skills"] == 2
    assert all(m["matched_skills"] >= 1 for m in matches)

    login(client, "client2@aifreelance.test")
    assert client.get("/api/projects/9/matches").status_code == 403
