import pytest
from fastapi.testclient import TestClient
from backend import main

@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(
        main, "DB_PATH", tmp_path / "test.db"
    )
    with TestClient(main.app) as test_client:
        yield test_client

def payload():
    return {
        "name": "Test campaign",
        "department": "Marketing",
        "channel": "Email",
        "status": "planned",
        "due_date": "2027-01-15"
    }

def test_health(client):
    assert client.get("/api/health").json() == {
        "status": "ok"
    }

def test_seed_data(client):
    response = client.get("/api/campaigns")
    assert response.status_code == 200
    assert len(response.json()) == 4

def test_create_campaign(client):
    response = client.post("/api/campaigns", json=payload())
    assert response.status_code == 201
    assert response.json()["name"] == "Test campaign"

def test_read_campaign(client):
    record = client.post(
        "/api/campaigns", json=payload()
    ).json()
    response = client.get(
        f"/api/campaigns/{record['id']}"
    )
    assert response.status_code == 200
    assert response.json()["id"] == record["id"]

def test_update_campaign(client):
    record = client.post(
        "/api/campaigns", json=payload()
    ).json()
    updated = payload()
    updated["status"] = "completed"

    response = client.put(
        f"/api/campaigns/{record['id']}",
        json=updated
    )
    assert response.status_code == 200
    assert response.json()["status"] == "completed"

def test_delete_campaign(client):
    record = client.post(
        "/api/campaigns", json=payload()
    ).json()
    url = f"/api/campaigns/{record['id']}"

    assert client.delete(url).status_code == 200
    assert client.get(url).status_code == 404

def test_invalid_status(client):
    data = payload()
    data["status"] = "invalid"
    assert client.post(
        "/api/campaigns", json=data
    ).status_code == 422

def test_empty_name(client):
    data = payload()
    data["name"] = "   "
    assert client.post(
        "/api/campaigns", json=data
    ).status_code == 422

def test_missing_campaign(client):
    assert client.get(
        "/api/campaigns/999999"
    ).status_code == 404

def test_stats(client):
    response = client.get("/api/stats")
    assert response.json() == {
        "total": 4,
        "planned": 1,
        "in_progress": 2,
        "completed": 1
    }

def test_persistence(client):
    record = client.post(
        "/api/campaigns", json=payload()
    ).json()

    with main.database() as conn:
        saved = conn.execute(
            "SELECT name FROM campaigns WHERE id = ?",
            (record["id"],)
        ).fetchone()

    assert saved["name"] == "Test campaign"

def test_sql_input_safety(client):
    data = payload()
    data["name"] = "Test'); DROP TABLE campaigns; --"

    response = client.post("/api/campaigns", json=data)
    assert response.status_code == 201
    assert response.json()["name"] == data["name"]
    assert client.get("/api/campaigns").status_code == 200
