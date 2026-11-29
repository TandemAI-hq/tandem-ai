from tests.conftest import fetch_one, login

# --- catalogue ---------------------------------------------------------------

def test_catalogue_is_public(client):
    categories = client.get("/api/categories").json()
    assert len(categories) == 6
    assert {"category_id", "category_name", "description", "skill_count", "service_count"} <= set(categories[0])
    assert len(client.get("/api/skills").json()) == 18
    assert len(client.get("/api/services").json()) == 12


def test_skills_and_services_filter_by_category(client):
    skills = client.get("/api/skills", params={"category_id": 3}).json()
    assert {s["skill_name"] for s in skills} == {"Text Classification", "Named Entity Recognition", "Sentiment Analysis"}
    assert all(s["category_name"] == "Natural Language Processing" for s in skills)
    assert len(client.get("/api/services", params={"category_id": 6}).json()) == 2


def test_admin_can_add_edit_and_delete_catalogue_items(client):
    login(client, "admin@aifreelance.test")

    category = client.post("/api/categories", json={"category_name": "Robotics", "description": "Robots"})
    assert category.status_code == 201, category.text
    category_id = category.json()["category_id"]

    skill = client.post("/api/skills", json={"category_id": category_id, "skill_name": "ROS", "description": ""})
    assert skill.status_code == 201
    skill_id = skill.json()["skill_id"]

    service = client.post("/api/services", json={
        "category_id": category_id, "service_name": "Robot Vision", "description": "", "base_price": 3000,
    })
    assert service.status_code == 201
    service_id = service.json()["service_id"]

    edited = client.put(f"/api/skills/{skill_id}", json={"category_id": category_id, "skill_name": "ROS 2", "description": "x"})
    assert edited.status_code == 200 and edited.json()["skill_name"] == "ROS 2"
    assert client.put(f"/api/categories/{category_id}", json={"category_name": "Robotics AI", "description": ""}).status_code == 200
    assert client.put(f"/api/services/{service_id}", json={
        "category_id": category_id, "service_name": "Robot Vision", "description": "", "base_price": 3500,
    }).json()["base_price"] == 3500

    # A category that still has skills cannot be deleted.
    assert client.delete(f"/api/categories/{category_id}").status_code == 400
    assert client.delete(f"/api/skills/{skill_id}").status_code == 200
    assert client.delete(f"/api/services/{service_id}").status_code == 200
    assert client.delete(f"/api/categories/{category_id}").status_code == 200
    assert len(client.get("/api/categories").json()) == 6


def test_catalogue_changes_need_admin(client):
    body = {"category_name": "Robotics", "description": ""}
    assert client.post("/api/categories", json=body).status_code == 401
    for email in ("freelancer1@aifreelance.test", "client1@aifreelance.test", "manager@aifreelance.test"):
        login(client, email)
        assert client.post("/api/categories", json=body).status_code == 403
        assert client.delete("/api/skills/1").status_code == 403


def test_delete_skill_in_use_is_400(client):
    login(client, "admin@aifreelance.test")
    response = client.delete("/api/skills/1")
    assert response.status_code == 400
    assert "in use" in response.json()["detail"]
    assert fetch_one(client, "SELECT COUNT(*) AS n FROM AISkill")["n"] == 18


def test_duplicate_or_invalid_catalogue_item_is_400(client):
    login(client, "admin@aifreelance.test")
    assert client.post("/api/skills", json={"category_id": 1, "skill_name": "XGBoost", "description": ""}).status_code == 400
    assert client.post("/api/skills", json={"category_id": 1, "skill_name": "  ", "description": ""}).status_code == 400
    assert client.post("/api/services", json={"category_id": 1, "service_name": "Free", "description": "", "base_price": 0}).status_code == 400
    assert client.put("/api/skills/9999", json={"category_id": 1, "skill_name": "Ghost", "description": ""}).status_code == 404


# --- freelancers -------------------------------------------------------------

def test_freelancer_list_and_filters(client):
    login(client, "client1@aifreelance.test")
    everyone = client.get("/api/freelancers").json()
    assert len(everyone) == 10
    assert {"freelancer_id", "full_name", "headline", "hourly_rate", "avg_rating", "skills"} <= set(everyone[0])

    with_object_detection = client.get("/api/freelancers", params={"skill_id": 10}).json()
    assert {f["full_name"] for f in with_object_detection} == {"Priya Nair", "Mei Tanaka"}

    in_gen_ai = client.get("/api/freelancers", params={"category_id": 5}).json()
    assert {f["full_name"] for f in in_gen_ai} == {"Ayesha Fernando", "Lucas Almeida", "Hannah Becker"}

    assert [f["full_name"] for f in client.get("/api/freelancers", params={"q": "tanaka"}).json()] == ["Mei Tanaka"]


def test_freelancer_list_needs_login(client):
    assert client.get("/api/freelancers").status_code == 401


def test_freelancer_detail(client):
    login(client, "client1@aifreelance.test")
    body = client.get("/api/freelancers/6").json()
    assert body["full_name"] == "Mei Tanaka"
    assert body["avg_rating"] == 5.0
    assert {s["skill_name"] for s in body["skills"]} >= {"Object Detection", "PyTorch"}
    assert {s["service_name"] for s in body["services"]} == {"Image Recognition System", "Video Analytics"}
    assert len(body["reviews"]) == 1 and body["reviews"][0]["rating"] == 5
    assert body["summary"]["projects_won"] == 2
    assert "password_hash" not in body
    assert client.get("/api/freelancers/9999").status_code == 404


def test_freelancer_updates_own_profile_skills_and_services(client):
    login(client, "freelancer5@aifreelance.test")
    updated = client.put("/api/freelancers/me", json={
        "full_name": "Daniel Okafor", "headline": "Senior BI developer", "bio": "New bio",
        "hourly_rate": 48.5, "country": "Nigeria", "experience_years": 5,
    })
    assert updated.status_code == 200 and updated.json()["headline"] == "Senior BI developer"

    skills = client.put("/api/freelancers/me/skills", json=[
        {"skill_id": 16, "proficiency": "Expert"}, {"skill_id": 1, "proficiency": "Beginner"},
    ])
    assert skills.status_code == 200
    assert {(s["skill_id"], s["proficiency"]) for s in skills.json()} == {(16, "Expert"), (1, "Beginner")}

    services = client.put("/api/freelancers/me/services", json=[{"service_id": 11, "price": 900}])
    assert services.status_code == 200
    assert [(s["service_id"], s["price"]) for s in services.json()] == [(11, 900)]


def test_invalid_skill_update_changes_nothing(client):
    login(client, "freelancer5@aifreelance.test")
    before = fetch_one(client, "SELECT COUNT(*) AS n FROM FreelancerSkill WHERE freelancer_id = 5")["n"]
    for body in ([{"skill_id": 9999, "proficiency": "Expert"}], [{"skill_id": 1, "proficiency": "Wizard"}]):
        assert client.put("/api/freelancers/me/skills", json=body).status_code == 400
    assert fetch_one(client, "SELECT COUNT(*) AS n FROM FreelancerSkill WHERE freelancer_id = 5")["n"] == before


def test_client_cannot_use_freelancer_profile_routes(client):
    login(client, "client1@aifreelance.test")
    assert client.put("/api/freelancers/me/skills", json=[]).status_code == 403


# --- clients -----------------------------------------------------------------

def test_client_detail_and_update(client):
    login(client, "client3@aifreelance.test")
    body = client.get("/api/clients/3").json()
    assert body["client_name"] == "FinEdge Analytics"
    assert body["summary"]["total_projects"] == 2
    assert body["avg_rating"] == 4.0          # one review from a freelancer
    assert len(body["reviews"]) == 1

    updated = client.put("/api/clients/me", json={
        "contact_name": "Oliver Grant", "organisation_name": "FinEdge Group", "country": "United Kingdom",
    })
    assert updated.status_code == 200 and updated.json()["client_name"] == "FinEdge Group"
    assert client.get("/api/clients/9999").status_code == 404


# --- dashboard ---------------------------------------------------------------

def test_dashboard_for_each_role(client):
    for email in ("freelancer1@aifreelance.test", "client1@aifreelance.test",
                  "admin@aifreelance.test", "manager@aifreelance.test"):
        login(client, email)
        body = client.get("/api/dashboard").json()
        assert len(body["stats"]) >= 4
        assert all({"label", "value", "kind"} <= set(s) for s in body["stats"])
        assert isinstance(body["recent_projects"], list)

    login(client, "client1@aifreelance.test")
    stats = {s["label"]: s["value"] for s in client.get("/api/dashboard").json()["stats"]}
    assert stats["Projects posted"] == 2
    assert stats["Total spent"] == 4800.0
