from fastapi.testclient import TestClient
from backend import main

def test_public_demo_is_read_only(tmp_path, monkeypatch):
    monkeypatch.setattr(
        main, "DB_PATH", tmp_path / "demo.db"
    )
    monkeypatch.setenv("PUBLIC_DEMO", "1")

    with TestClient(main.app) as client:
        assert client.get("/api/campaigns").status_code == 200
        assert client.get(
            "/api/analytics/report"
        ).status_code == 200

        for method in ["POST", "PUT", "PATCH", "DELETE"]:
            response = client.request(
                method, "/api/campaigns/1"
            )
            assert response.status_code == 403
