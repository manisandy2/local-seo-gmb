
from uuid import uuid4


def test_not_found_error_format(client):
    response = client.get("/api/v1/unknown-endpoint")

    assert response.status_code == 404

    data = response.json()

    assert data["error"]["code"] == "http_error"
    assert data["error"]["message"] == "Not Found"
    assert data["request_id"] is not None


def test_validation_error_format(client):
    # Register a user.
    email = f"validation-{uuid4().hex}@example.com"
    password = "SecurePassword123!"

    registration = client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "password": password,
            "full_name": "Validation Test",
        },
    )

    assert registration.status_code == 201

    # Login and obtain access token.
    login = client.post(
        "/api/v1/auth/login",
        json={
            "email": email,
            "password": password,
        },
    )

    assert login.status_code == 200

    access_token = login.json()["access_token"]

    # Submit invalid organization data with authentication.
    response = client.post(
        "/api/v1/organizations",
        headers={
            "Authorization": f"Bearer {access_token}",
        },
        json={
            "name": "Invalid Organization",
            "slug": "Invalid Slug!",
        },
    )

    assert response.status_code == 422

    data = response.json()

    assert data["error"]["code"] == "validation_error"
    assert data["error"]["message"] == "Request validation failed"
    assert len(data["error"]["details"]) > 0
    assert data["request_id"] is not None


def test_request_id_header(client):
    custom_request_id = "localseo-test-request-001"

    response = client.get(
        "/api/v1/health",
        headers={"X-Request-ID": custom_request_id},
    )

    assert response.status_code == 200
    assert response.headers["X-Request-ID"] == custom_request_id
