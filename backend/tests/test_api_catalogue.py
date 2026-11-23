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
