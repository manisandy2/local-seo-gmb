from uuid import uuid4

from app.core.config import settings


def register_and_login(client):
    email = f"logout-{uuid4().hex}@example.com"
    password = "SecurePassword123!"

    registration = client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "password": password,
            "full_name": "Logout Test",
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

    return login


def test_logout_revokes_refresh_token_and_clears_cookie(client):
    login = register_and_login(client)

    old_refresh_token = login.cookies.get(
        settings.refresh_cookie_name
    )

    assert old_refresh_token

    response = client.post("/api/v1/auth/logout")

    assert response.status_code == 204
    assert response.content == b""

    cookie_header = response.headers.get("set-cookie", "").lower()

    assert f"{settings.refresh_cookie_name}=" in cookie_header
    assert "max-age=0" in cookie_header
    assert "httponly" in cookie_header
    assert "path=/api/v1/auth" in cookie_header

    # A revoked refresh token must not be usable again.
    refresh_response = client.post(
        "/api/v1/auth/refresh",
        cookies={
            settings.refresh_cookie_name: old_refresh_token,
        },
    )

    assert refresh_response.status_code == 401
    assert (
        refresh_response.json()["error"]["code"]
        == "invalid_refresh_token"
    )


def test_logout_without_cookie_returns_204(client):
    response = client.post("/api/v1/auth/logout")

    assert response.status_code == 204
    assert response.content == b""

    cookie_header = response.headers.get("set-cookie", "").lower()

    assert "max-age=0" in cookie_header
    assert "httponly" in cookie_header


def test_repeated_logout_returns_204(client):
    login = register_and_login(client)

    assert login.cookies.get(settings.refresh_cookie_name)

    first_logout = client.post("/api/v1/auth/logout")
    second_logout = client.post("/api/v1/auth/logout")

    assert first_logout.status_code == 204
    assert second_logout.status_code == 204
