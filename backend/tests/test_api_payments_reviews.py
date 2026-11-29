from tests.conftest import fetch_one, login


def _pay(client, assignment_id, amount, method="Card"):
    return client.post(f"/api/assignments/{assignment_id}/payments", json={"amount": amount, "method": method})


# --- payments ----------------------------------------------------------------

def test_pay_in_instalments_until_paid(client):
    login(client, "client6@aifreelance.test")           # assignment 5: agreed 2900, already paid 1500
    first = _pay(client, 5, 400)
    assert first.status_code == 201, first.text
    assert first.json()["assignment"] == {"amount_paid": 1900, "outstanding_amount": 1000, "payment_status": "Partially Paid"}

    second = _pay(client, 5, 1000, "Bank Transfer")
    assert second.json()["assignment"]["payment_status"] == "Paid"
    assert second.json()["assignment"]["outstanding_amount"] == 0

    extra = _pay(client, 5, 0.01)
    assert extra.status_code == 400 and "outstanding" in extra.json()["detail"]


def test_unpaid_assignment_becomes_paid_in_one_payment(client):
    login(client, "client8@aifreelance.test")           # assignment 6: agreed 2500, nothing completed yet
    assert fetch_one(client, "SELECT payment_status FROM Assignment WHERE assignment_id = 6")["payment_status"] == "Unpaid"
    assert _pay(client, 6, 2500).json()["assignment"]["payment_status"] == "Paid"


def test_overpayment_and_bad_input_are_400(client):
    login(client, "client6@aifreelance.test")
    before = fetch_one(client, "SELECT COUNT(*) AS n FROM Payment")["n"]
    assert _pay(client, 5, 1400.01).status_code == 400
    assert _pay(client, 5, 0).status_code == 400
    assert _pay(client, 5, -20).status_code == 400
    assert _pay(client, 5, 100, "Cheque").status_code == 400
    assert _pay(client, 9999, 100).status_code == 404
    assert fetch_one(client, "SELECT COUNT(*) AS n FROM Payment")["n"] == before


def test_other_client_cannot_pay_on_someone_elses_assignment(client):
    login(client, "client1@aifreelance.test")
    assert _pay(client, 5, 100).status_code == 403
    login(client, "freelancer2@aifreelance.test")       # the assigned freelancer cannot pay either
    assert _pay(client, 5, 100).status_code == 403
    assert fetch_one(client, "SELECT amount_paid FROM Assignment WHERE assignment_id = 5")["amount_paid"] == 1500


def test_payment_on_cancelled_project_is_400(client):
    login(client, "client5@aifreelance.test")           # assignment 10 belongs to cancelled project 14
    assert _pay(client, 10, 100).status_code == 400


def test_my_payments_and_assignments(client):
    login(client, "freelancer1@aifreelance.test")
    payments = client.get("/api/payments/mine").json()
    assert len(payments) == 4 and {p["status"] for p in payments} == {"Completed", "Failed"}
    assert {"payment_id", "project_id", "title", "amount", "method", "status", "payment_date", "other_party"} <= set(payments[0])
    assert all(p["other_party"] == "FinEdge Analytics" for p in payments)

    login(client, "client3@aifreelance.test")
    assert len(client.get("/api/payments/mine").json()) == 5

    login(client, "freelancer6@aifreelance.test")
    assignments = client.get("/api/assignments/mine").json()
    assert {a["project_id"] for a in assignments} == {1, 14}
    assert {"title", "project_status", "agreed_amount", "amount_paid", "outstanding_amount", "payment_status", "start_date"} <= set(assignments[0])

    login(client, "client5@aifreelance.test")
    assert {a["project_id"] for a in client.get("/api/assignments/mine").json()} == {4, 14}


def test_admin_payment_list_is_for_staff_only(client):
    login(client, "admin@aifreelance.test")
    rows = client.get("/api/admin/payments").json()
    assert len(rows) == 20
    assert {"client_name", "freelancer_name", "title", "amount", "status"} <= set(rows[0])
    login(client, "manager@aifreelance.test")
    assert client.get("/api/admin/payments").status_code == 200
    login(client, "client1@aifreelance.test")
    assert client.get("/api/admin/payments").status_code == 403


# --- reviews -----------------------------------------------------------------

def test_both_sides_review_after_completion(client):
    login(client, "client6@aifreelance.test")
    assert client.post("/api/projects/5/complete").status_code == 200

    by_client = client.post("/api/projects/5/reviews", json={"rating": 5, "comment": "Great chatbot"})
    assert by_client.status_code == 201, by_client.text
    assert client.post("/api/projects/5/reviews", json={"rating": 4, "comment": "Again"}).status_code == 400

    login(client, "freelancer2@aifreelance.test")
    assert client.post("/api/projects/5/reviews", json={"rating": 4, "comment": "Clear brief"}).status_code == 201

    directions = {r["direction"]: r["rating"] for r in client.get("/api/projects/5").json()["reviews"]}
    assert directions == {"ClientToFreelancer": 5, "FreelancerToClient": 4}
    assert client.get("/api/freelancers/2/reviews").json()[0]["comment"] == "Great chatbot"
    assert client.get("/api/clients/6/reviews").json()[0]["rating"] == 4
    assert client.get("/api/freelancers/2").json()["avg_rating"] == 5.0


def test_review_before_completion_is_400(client):
    login(client, "client9@aifreelance.test")           # project 7 is still In Progress
    response = client.post("/api/projects/7/reviews", json={"rating": 5, "comment": "Early"})
    assert response.status_code == 400 and "completed projects" in response.json()["detail"]


def test_outsider_cannot_review(client):
    before = fetch_one(client, "SELECT COUNT(*) AS n FROM Review")["n"]
    for email in ("client2@aifreelance.test", "freelancer1@aifreelance.test", "admin@aifreelance.test"):
        login(client, email)                            # project 4 is completed, with client 5 and freelancer 8
        assert client.post("/api/projects/4/reviews", json={"rating": 1, "comment": "x"}).status_code == 403
    assert fetch_one(client, "SELECT COUNT(*) AS n FROM Review")["n"] == before


def test_rating_must_be_one_to_five(client):
    login(client, "freelancer8@aifreelance.test")       # may still review project 4
    for rating in (0, 6):
        assert client.post("/api/projects/4/reviews", json={"rating": rating, "comment": ""}).status_code == 400
    assert client.post("/api/projects/4/reviews", json={"rating": 5, "comment": ""}).status_code == 201


# --- disputes ----------------------------------------------------------------

def test_dispute_raise_and_resolve(client):
    login(client, "freelancer2@aifreelance.test")
    raised = client.post("/api/projects/5/disputes", json={"subject": "Unclear scope", "description": "Requirements keep changing."})
    assert raised.status_code == 201, raised.text
    dispute_id = raised.json()["dispute_id"]
    assert dispute_id in {d["dispute_id"] for d in client.get("/api/disputes/mine").json()}

    login(client, "client6@aifreelance.test")           # the other party sees it too
    assert dispute_id in {d["dispute_id"] for d in client.get("/api/disputes/mine").json()}

    login(client, "admin@aifreelance.test")
    listed = client.get("/api/admin/disputes").json()
    assert len(listed) == 11
    assert {"project_title", "raised_by_name", "status", "subject"} <= set(listed[0])
    assert len(client.get("/api/admin/disputes", params={"status": "Open"}).json()) == 3

    assert client.put(f"/api/admin/disputes/{dispute_id}", json={"status": "Resolved", "resolution_note": " "}).status_code == 400
    assert client.put(f"/api/admin/disputes/{dispute_id}", json={"status": "Sorted", "resolution_note": "x"}).status_code == 400
    assert client.put(f"/api/admin/disputes/{dispute_id}", json={"status": "Under Review", "resolution_note": ""}).status_code == 200

    resolved = client.put(f"/api/admin/disputes/{dispute_id}", json={"status": "Resolved", "resolution_note": "Scope agreed in writing."})
    assert resolved.status_code == 200
    row = fetch_one(client, "SELECT * FROM Dispute WHERE dispute_id = ?", (dispute_id,))
    assert (row["status"], row["resolved_by_staff_id"], row["resolution_note"]) == ("Resolved", 1, "Scope agreed in writing.")
    assert row["resolved_at"] is not None
    # Resolving a dispute is record-keeping only: the project is untouched.
    assert fetch_one(client, "SELECT status FROM Project WHERE project_id = 5")["status"] == "In Progress"
    assert client.put("/api/admin/disputes/9999", json={"status": "Open", "resolution_note": ""}).status_code == 404


def test_only_parties_raise_disputes(client):
    body = {"subject": "Not mine", "description": "I am not part of this project."}
    for email in ("freelancer1@aifreelance.test", "client1@aifreelance.test", "admin@aifreelance.test"):
        login(client, email)
        assert client.post("/api/projects/5/disputes", json=body).status_code == 403
    login(client, "client6@aifreelance.test")
    assert client.post("/api/projects/5/disputes", json={"subject": " ", "description": "x"}).status_code == 400
    assert fetch_one(client, "SELECT COUNT(*) AS n FROM Dispute")["n"] == 10


def test_dispute_admin_routes_need_admin(client):
    login(client, "manager@aifreelance.test")
    assert client.get("/api/admin/disputes").status_code == 403
    login(client, "client1@aifreelance.test")
    assert client.put("/api/admin/disputes/3", json={"status": "Resolved", "resolution_note": "x"}).status_code == 403
