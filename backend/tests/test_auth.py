from uuid import uuid4


def test_register_user_success(client):
    email = f"user-{uuid4().hex}@example.com"

    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "password": "SecurePassword123!",
            "full_name": "Test User",
        },
    )

    assert response.status_code == 201

    data = response.json()

    assert data["email"] == email
    assert data["full_name"] == "Test User"
    assert data["is_active"] is True
    assert data["is_verified"] is False

    assert "password" not in data
    assert "hashed_password" not in data


def test_register_duplicate_email(client):
    email = f"duplicate-{uuid4().hex}@example.com"

    payload = {
        "email": email,
        "password": "SecurePassword123!",
        "full_name": "Test User",
    }

    first = client.post(
        "/api/v1/auth/register",
        json=payload,
    )

    second = client.post(
        "/api/v1/auth/register",
        json=payload,
    )

    assert first.status_code == 201
    assert second.status_code == 409

    assert (
        second.json()["error"]["code"]
        == "user_email_conflict"
    )


def test_register_invalid_email(client):
    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": "invalid-email",
            "password": "SecurePassword123!",
        },
    )

    assert response.status_code == 422


def test_register_short_password(client):
    response = client.post(
        "/api/v1/auth/register",
        json={
            "email": f"short-{uuid4().hex}@example.com",
            "password": "short",
        },
    )

    assert response.status_code == 422
