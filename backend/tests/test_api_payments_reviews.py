from tests.conftest import fetch_one, login


def _pay(client, assignment_id, amount, method="Card"):
    return client.post(f"/api/assignments/{assignment_id}/payments", json={"amount": amount, "method": method})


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


def test_rating_must_be_one_to_five(client):
    login(client, "freelancer8@aifreelance.test")       # may still review project 4
    for rating in (0, 6):
        assert client.post("/api/projects/4/reviews", json={"rating": rating, "comment": ""}).status_code == 400
    assert client.post("/api/projects/4/reviews", json={"rating": 5, "comment": ""}).status_code == 201
