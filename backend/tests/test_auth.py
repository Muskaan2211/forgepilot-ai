from fastapi.testclient import TestClient
from app.main import app


def test_demo_login_and_me():
    with TestClient(app) as client:
        login = client.post("/api/v1/auth/demo", json={"display_name": "Muskaan"})
        assert login.status_code == 200
        assert login.json()["token_type"] == "bearer"
        me = client.get("/api/v1/auth/me")
        assert me.status_code == 200
        assert me.json()["user"]["name"] == "Muskaan"
