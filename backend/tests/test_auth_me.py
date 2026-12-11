from uuid import uuid4


def register_and_login(client):
    email = f"me-{uuid4().hex}@example.com"
    password = "SecurePassword123!"

    registration = client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "password": password,
            "full_name": "Current User Test",
        },
    )

    assert registration.status_code == 201

    login = client.post(
        "/api/v1/auth/login",
        json={
            "email": email,
            "password": password,
        },
    )

    assert login.status_code == 200

    return registration.json(), login.json()["access_token"]


def test_get_current_user_success(client):
    registration, access_token = register_and_login(client)

    response = client.get(
        "/api/v1/auth/me",
        headers={
            "Authorization": f"Bearer {access_token}",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == registration["id"]
    assert data["email"] == registration["email"]
    assert data["full_name"] == "Current User Test"
    assert data["is_active"] is True

    assert "password" not in data
    assert "hashed_password" not in data


def test_get_current_user_without_token(client):
    response = client.get("/api/v1/auth/me")

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "invalid_access_token"


def test_get_current_user_with_invalid_token(client):
    response = client.get(
        "/api/v1/auth/me",
        headers={
            "Authorization": "Bearer invalid.jwt.token",
        },
    )

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "invalid_access_token"


def test_get_current_user_with_wrong_auth_scheme(client):
    response = client.get(
        "/api/v1/auth/me",
        headers={
            "Authorization": "Basic invalid-token",
        },
    )

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "invalid_access_token"
