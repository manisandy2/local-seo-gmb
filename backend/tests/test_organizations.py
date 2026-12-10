from uuid import uuid4


def test_create_organization(client):
    slug = f"test-{uuid4().hex[:12]}"

    response = client.post(
        "/api/v1/organizations",
        json={
            "name": "Test Organization",
            "slug": slug,
        },
    )

    assert response.status_code == 201

    data = response.json()

    assert data["name"] == "Test Organization"
    assert data["slug"] == slug
    assert isinstance(data["id"], int)
    assert data["created_at"] is not None


def test_duplicate_organization_slug(client):
    slug = f"duplicate-{uuid4().hex[:12]}"

    payload = {
        "name": "First Organization",
        "slug": slug,
    }

    first = client.post(
        "/api/v1/organizations",
        json=payload,
    )

    second = client.post(
        "/api/v1/organizations",
        json={
            "name": "Second Organization",
            "slug": slug,
        },
    )

    assert first.status_code == 201
    assert second.status_code == 409
    assert second.json()["error"]["code"] == "organization_slug_conflict"


def test_invalid_organization_slug(client):
    response = client.post(
        "/api/v1/organizations",
        json={
            "name": "Invalid Organization",
            "slug": "Invalid Slug!",
        },
    )

    assert response.status_code == 422
