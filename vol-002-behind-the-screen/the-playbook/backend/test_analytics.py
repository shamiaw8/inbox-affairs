import pytest
from fastapi.testclient import TestClient
from backend import main

BASE = "/api/analytics/report"
OPS = "/api/operations"

@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(
        main, "DB_PATH", tmp_path / "analytics_test.db"
    )

    with TestClient(main.app) as c:
        yield c


def report(client, day="2026-11-29"):
    response = client.get(BASE, params={"as_of": day})
    assert response.status_code == 200
    return response.json()


def test_report_endpoint(client):
    data = report(client)
    assert data["as_of"] == "2026-11-29"


def test_campaign_totals(client):
    data = report(client)["campaigns"]
    assert data["total"] == 4
    assert data["planned"] == 1
    assert data["in_progress"] == 2
    assert data["completed"] == 1


def test_task_totals(client):
    data = report(client)["tasks"]
    assert data["total"] == 5
    assert data["completed"] == 2
    assert data["open"] == 3
    assert data["high_priority_open"] == 2


def test_completion_rate(client):
    assert report(client)["tasks"]["completion_rate"] == 40.0


def test_department_aggregation(client):
    departments = report(client)["departments"]

    marketing = next(
        d for d in departments
        if d["department"] == "Marketing"
    )

    assert marketing["assigned"] == 2
    assert marketing["completed"] == 1
    assert marketing["completion_rate"] == 50.0


def test_employee_workload(client):
    workload = report(client)["workload"]

    assert len(workload) == 4
    assert sum(e["assigned"] for e in workload) == 5
    assert sum(e["open"] for e in workload) == 3


def test_no_overdue_tasks(client):
    assert report(client)["tasks"]["overdue"] == 0


def test_overdue_tasks(client):
    data = report(client, "2027-09-13")
    assert data["tasks"]["overdue"] == 3
    assert len(data["overdue_tasks"]) == 3


def test_completed_tasks_not_overdue(client):
    data = report(client, "2027-12-01")

    assert all(
        t["status"] != "completed"
        for t in data["overdue_tasks"]
    )


def test_deadline_boundary(client):
    data = report(client, "2027-09-10")

    assert data["tasks"]["overdue"] == 0


def test_days_overdue(client):
    data = report(client, "2027-09-13")

    task = next(
        t for t in data["overdue_tasks"]
        if t["title"] == "Confirm staffing assignments"
    )

    assert task["days_overdue"] == 3


def test_event_readiness(client):
    events = report(client)["events"]

    opener = next(
        e for e in events
        if e["name"] == "Season opener"
    )

    assert opener["readiness"] == 40.0


def test_empty_event_readiness(client):
    events = report(client)["events"]

    empty = next(e for e in events if e["assigned"] == 0)

    assert empty["readiness"] == 0


def test_live_task_update(client):
    tasks = client.get(OPS + "/tasks").json()

    task = next(
        t for t in tasks if t["status"] != "completed"
    )

    response = client.patch(
        OPS + f"/tasks/{task['id']}",
        json={"status": "completed"}
    )

    assert response.status_code == 200
    assert report(client)["tasks"]["completion_rate"] == 60.0


def test_live_campaign_update(client):
    response = client.post("/api/campaigns", json={
        "name": "Analytics test campaign",
        "department": "Marketing",
        "channel": "SMS",
        "status": "planned",
        "due_date": "2027-01-01"
    })

    assert response.status_code == 201
    assert report(client)["campaigns"]["total"] == 5


def test_zero_task_employee(client):
    response = client.post(OPS + "/employees", json={
        "name": "New employee",
        "department": "Technology"
    })

    assert response.status_code == 201

    employee = next(
        e for e in report(client)["workload"]
        if e["name"] == "New employee"
    )

    assert employee["assigned"] == 0
    assert employee["open"] == 0


def test_channel_totals(client):
    channels = report(client)["channels"]

    assert sum(c["total"] for c in channels) == 4

    email = next(
        c for c in channels if c["channel"] == "Email"
    )

    assert email["total"] == 2


def test_invalid_reference_date(client):
    response = client.get(
        BASE, params={"as_of": "not-a-date"}
    )

    assert response.status_code == 422


def test_empty_task_database(client):
    for event in client.get(OPS + "/events").json():
        response = client.delete(
            OPS + f"/events/{event['id']}"
        )
        assert response.status_code == 200

    data = report(client)

    assert data["tasks"]["total"] == 0
    assert data["tasks"]["completion_rate"] == 0
    assert data["event_count"] == 0


def test_overdue_campaigns(client):
    data = report(client, "2027-12-01")

    assert data["campaigns"]["overdue"] == 3
    assert len(data["overdue_campaigns"]) == 3

    assert all(
        c["status"] != "completed"
        for c in data["overdue_campaigns"]
    )
