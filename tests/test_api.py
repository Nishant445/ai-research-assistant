from fastapi.testclient import TestClient

from app.main import app


def test_root():
    with TestClient(app) as client:
        response = client.get("/")

    assert response.status_code == 200
    assert "message" in response.json()


def test_health_check():
    with TestClient(app) as client:
        response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_configuration_status():
    with TestClient(app) as client:
        response = client.get("/api/v1/config/status")

    assert response.status_code == 200

    data = response.json()

    assert isinstance(data["gemini_configured"], bool)
    assert isinstance(data["tavily_configured"], bool)

    assert "gemini_api_key" not in data
    assert "tavily_api_key" not in data
