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


def test_project_detail_shape(client):
    login(client, "freelancer2@aifreelance.test")
    body = client.get("/api/projects/9").json()
    assert body["title"] == "Clinical notes entity extraction"
    assert body["client"]["client_name"] == "MediScan Lanka"
    assert {s["skill_name"] for s in body["skills"]} == {"Named Entity Recognition", "Text Classification"}
    assert body["service_name"] == "Document Text Mining"
    assert body["proposal_count"] == 3
    assert body["assignment"] is None
    assert body["my_proposal"]["bid_amount"] == 3100       # freelancer 2's own proposal
    assert body["viewer"] == {"is_owner": False, "is_assigned_freelancer": False}

    login(client, "client1@aifreelance.test")
    assert client.get("/api/projects/9").json()["viewer"]["is_owner"] is True
    assert client.get("/api/projects/9").json()["my_proposal"] is None

    login(client, "freelancer6@aifreelance.test")
    assert client.get("/api/projects/1").json()["viewer"]["is_assigned_freelancer"] is True


def test_unknown_project_is_404(client):
    login(client, "client1@aifreelance.test")
    assert client.get("/api/projects/9999").status_code == 404
    assert client.get("/api/projects/9999/proposals").status_code == 404
    assert client.post("/api/projects/9999/complete").status_code == 404
    assert client.post("/api/proposals/9999/accept").status_code == 404
    login(client, "freelancer1@aifreelance.test")
    assert _propose(client, 9999, "freelancer1@aifreelance.test").status_code == 404


# --- listing -----------------------------------------------------------------

def test_project_list_filters_and_paging(client):
    login(client, "freelancer1@aifreelance.test")
    everything = client.get("/api/projects").json()
    assert everything["total"] == 15 and len(everything["items"]) == 15
    assert {"project_id", "title", "budget", "status", "client_name", "service_name", "skills", "proposal_count"} <= set(everything["items"][0])

    open_only = client.get("/api/projects", params={"status": "Open"}).json()
    assert open_only["total"] == 3 and {p["status"] for p in open_only["items"]} == {"Open"}

    assert client.get("/api/projects", params={"category_id": 4}).json()["total"] == 3      # computer vision services
    assert client.get("/api/projects", params={"skill_id": 13}).json()["total"] == 4        # needs prompt engineering
    chatbots = client.get("/api/projects", params={"q": "ChatBot"}).json()
    assert [p["title"] for p in chatbots["items"]] == ["Student support chatbot", "Restaurant booking chatbot"]

    page = client.get("/api/projects", params={"limit": 5, "offset": 10}).json()
    assert page["total"] == 15 and len(page["items"]) == 5

    newest_first = [p["project_id"] for p in client.get("/api/projects", params={"limit": 3}).json()["items"]]
    assert newest_first == [11, 10, 9]


def test_project_list_mine_for_client(client):
    login(client, "client3@aifreelance.test")
    mine = client.get("/api/projects", params={"mine": 1}).json()
    assert mine["total"] == 2 and {p["project_id"] for p in mine["items"]} == {3, 8}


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


def test_duplicate_and_closed_project_proposals_are_400(client):
    duplicate = _propose(client, 9, "freelancer2@aifreelance.test")       # already proposed in the sample data
    assert duplicate.status_code == 400 and "already submitted" in duplicate.json()["detail"]
    closed = _propose(client, 5, "freelancer1@aifreelance.test")          # project 5 is In Progress
    assert closed.status_code == 400 and "open projects" in closed.json()["detail"]
    assert _propose(client, 10, "freelancer1@aifreelance.test", bid=0).status_code == 400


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


# --- who may see a project's payment figures --------------------------------

MONEY_FIELDS = {"agreed_amount", "platform_fee", "amount_paid", "outstanding_amount", "payment_status"}


def test_payment_figures_are_hidden_from_people_outside_the_project(client):
    # Project 2 belongs to client 2 and is assigned to freelancer 9.
    for email in ("freelancer1@aifreelance.test", "client1@aifreelance.test"):
        login(client, email)
        assignment = client.get("/api/projects/2").json()["assignment"]
        assert assignment["freelancer_name"] == "Tharindu Silva"      # who is assigned stays visible
        assert not MONEY_FIELDS & set(assignment), email


def test_payment_figures_are_shown_to_the_parties_and_staff(client):
    for email in ("client2@aifreelance.test", "freelancer9@aifreelance.test",
                  "admin@aifreelance.test", "manager@aifreelance.test"):
        login(client, email)
        assignment = client.get("/api/projects/2").json()["assignment"]
        assert MONEY_FIELDS <= set(assignment), email
        assert assignment["agreed_amount"] == 2300
