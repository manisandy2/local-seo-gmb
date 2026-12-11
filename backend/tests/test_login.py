from uuid import uuid4

from app.core.tokens import decode_access_token


def test_login_success(client):
    email = f"login-{uuid4().hex}@example.com"

    registration = client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "password": "SecurePassword123!",
            "full_name": "Login Test",
        },
    )

    assert registration.status_code == 201

    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": email,
            "password": "SecurePassword123!",
        },
    )

    assert response.status_code == 200
    cookie = response.headers.get("set-cookie", "")

    assert "localseo_refresh=" in cookie
    assert "httponly" in cookie.lower()
    assert "samesite=lax" in cookie.lower()
    assert "max-age=604800" in cookie.lower()
    assert "path=/api/v1/auth" in cookie.lower()
    assert "secure" not in cookie.lower()

    assert "refresh_token" not in response.json()

    data = response.json()

    assert data["access_token"]
    assert data["token_type"] == "bearer"
    assert data["expires_in"] == 1800

    assert data["user"]["email"] == email
    assert data["user"]["full_name"] == "Login Test"

    assert "password" not in data["user"]
    assert "hashed_password" not in data["user"]

    token_payload = decode_access_token(data["access_token"])

    assert token_payload["sub"] == str(registration.json()["id"])
    assert token_payload["type"] == "access"


def test_login_wrong_password(client):
    email = f"wrong-{uuid4().hex}@example.com"

    client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "password": "SecurePassword123!",
        },
    )

    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": email,
            "password": "WrongPassword123!",
        },
    )

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "invalid_credentials"


def test_login_unknown_email(client):
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": f"unknown-{uuid4().hex}@example.com",
            "password": "SecurePassword123!",
        },
    )

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "invalid_credentials"


def test_login_invalid_email(client):
    response = client.post(
        "/api/v1/auth/login",
        json={
            "email": "invalid-email",
            "password": "SecurePassword123!",
        },
    )

    assert response.status_code == 422
