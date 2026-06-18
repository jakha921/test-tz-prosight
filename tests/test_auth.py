from fastapi.testclient import TestClient


def test_login_returns_bearer_token(client: TestClient) -> None:
    response = client.post("/auth/token", json={"username": "admin", "password": "admin"})

    assert response.status_code == 200
    body = response.json()
    assert body["tokenType"] == "bearer"
    assert body["accessToken"]


def test_login_rejects_invalid_password(client: TestClient) -> None:
    response = client.post("/auth/token", json={"username": "admin", "password": "wrong"})

    assert response.status_code == 401
