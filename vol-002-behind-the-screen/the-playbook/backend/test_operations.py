import pytest
from fastapi.testclient import TestClient
from backend import main

BASE = "/api/operations"

@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(
        main, "DB_PATH", tmp_path / "operations_test.db"
    )
    with TestClient(main.app) as c:
        yield c


def task_payload(client):
    event = client.get(BASE + "/events").json()[0]
    employee = client.get(BASE + "/employees").json()[0]

    return {
        "event_id": event["id"],
        "employee_id": employee["id"],
        "title": "Test event task",
        "priority": "high",
        "status": "pending",
        "due_date": "2027-09-01"
    }


def test_events_seeded(client):
    assert len(client.get(BASE + "/events").json()) == 3


def test_employees_seeded(client):
    assert len(client.get(BASE + "/employees").json()) == 4


def test_tasks_seeded(client):
    assert len(client.get(BASE + "/tasks").json()) == 5


def test_create_event(client):
    response = client.post(BASE + "/events", json={
        "name": "Test event",
        "event_date": "2027-10-01",
        "venue": "Test stadium"
    })
    assert response.status_code == 201


def test_update_event(client):
    event = client.get(BASE + "/events").json()[0]

    response = client.put(
        BASE + f"/events/{event['id']}",
        json={
            "name": "Updated event",
            "event_date": "2027-10-01",
            "venue": "Updated venue"
        }
    )

    assert response.status_code == 200
    assert any(
        e["name"] == "Updated event"
        for e in client.get(BASE + "/events").json()
    )


def test_create_employee(client):
    response = client.post(BASE + "/employees", json={
        "name": "Test employee",
        "department": "Technology"
    })
    assert response.status_code == 201


def test_create_task(client):
    response = client.post(
        BASE + "/tasks", json=task_payload(client)
    )
    assert response.status_code == 201


def test_task_join(client):
    task = client.get(BASE + "/tasks").json()[0]

    assert task["employee_name"]
    assert task["event_name"]
    assert task["department"]


def test_invalid_foreign_key(client):
    data = task_payload(client)
    data["employee_id"] = 999999

    response = client.post(BASE + "/tasks", json=data)
    assert response.status_code == 400


def test_invalid_priority(client):
    data = task_payload(client)
    data["priority"] = "invalid"

    response = client.post(BASE + "/tasks", json=data)
    assert response.status_code == 422


def test_update_task(client):
    data = task_payload(client)
    task = client.post(BASE + "/tasks", json=data).json()

    data["title"] = "Updated task"

    response = client.put(
        BASE + f"/tasks/{task['id']}", json=data
    )

    assert response.status_code == 200
    assert any(
        t["title"] == "Updated task"
        for t in client.get(BASE + "/tasks").json()
    )


def test_readiness_updates(client):
    events = client.get(BASE + "/events").json()
    event = next(e for e in events if e["task_count"] == 5)

    assert event["readiness"] == 40.0

    tasks = client.get(
        BASE + "/tasks",
        params={"event_id": event["id"]}
    ).json()

    task = next(t for t in tasks if t["status"] != "completed")

    response = client.patch(
        BASE + f"/tasks/{task['id']}",
        json={"status": "completed"}
    )

    assert response.status_code == 200

    updated = next(
        e for e in client.get(BASE + "/events").json()
        if e["id"] == event["id"]
    )

    assert updated["readiness"] == 60.0


def test_delete_task(client):
    task = client.post(
        BASE + "/tasks", json=task_payload(client)
    ).json()

    response = client.delete(
        BASE + f"/tasks/{task['id']}"
    )

    assert response.status_code == 200
    assert all(
        t["id"] != task["id"]
        for t in client.get(BASE + "/tasks").json()
    )


def test_cascade_delete(client):
    event = next(
        e for e in client.get(BASE + "/events").json()
        if e["task_count"] == 5
    )

    response = client.delete(
        BASE + f"/events/{event['id']}"
    )

    assert response.status_code == 200
    assert client.get(
        BASE + "/tasks",
        params={"event_id": event["id"]}
    ).json() == []
