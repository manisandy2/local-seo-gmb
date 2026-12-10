from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_root_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["message"] == "Welcome to LocalSEO AI API"


def test_health_endpoint(monkeypatch):
    from app.api.v1.endpoints import health

    monkeypatch.setattr(
        health,
        "check_redis_connection",
        lambda: True,
    )

    response = client.get("/api/v1/health")

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "healthy"
    assert data["application"] == "LocalSEO AI API"
    assert data["environment"] == "development"
    assert data["dependencies"]["redis"] == "connected"


def test_health_endpoint_when_redis_is_unavailable(monkeypatch):
    from app.api.v1.endpoints import health
    from redis.exceptions import ConnectionError

    def raise_connection_error():
        raise ConnectionError("Redis unavailable")

    monkeypatch.setattr(
        health,
        "check_redis_connection",
        raise_connection_error,
    )

    response = client.get("/api/v1/health")

    assert response.status_code == 503
    assert response.json()["status"] == "degraded"
    assert response.json()["dependencies"]["redis"] == "unavailable"
