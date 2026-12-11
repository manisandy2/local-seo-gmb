
from uuid import uuid4
import pytest
from sqlalchemy import select
from app.models.organization import Organization
from app.models.organization_membership import OrganizationMembership
from app.models.user import User

def register_and_login(client):
    """Register a test user and return authentication details."""

    email = f"org-{uuid4().hex}@example.com"
    password = "SecurePassword123!"

    registration = client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "password": password,
            "full_name": "Organization Owner",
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

    access_token = login.json()["access_token"]

    return {
        "user_id": registration.json()["id"],
        "headers": {
            "Authorization": f"Bearer {access_token}",
        },
    }


def test_create_organization_requires_authentication(client):
    response = client.post(
        "/api/v1/organizations",
        json={
            "name": "Test Organization",
            "slug": f"test-{uuid4().hex[:12]}",
        },
    )

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "invalid_access_token"


def test_create_organization(client, db_session):
    auth = register_and_login(client)
    slug = f"test-{uuid4().hex[:12]}"

    response = client.post(
        "/api/v1/organizations",
        headers=auth["headers"],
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

    # Verify creator automatically receives owner membership.
    membership = db_session.scalar(
        select(OrganizationMembership).where(
            OrganizationMembership.organization_id == data["id"],
            OrganizationMembership.user_id == auth["user_id"],
        )
    )

    assert membership is not None
    assert membership.role == "owner"


def test_duplicate_organization_slug(client):
    auth = register_and_login(client)
    slug = f"duplicate-{uuid4().hex[:12]}"

    payload = {
        "name": "First Organization",
        "slug": slug,
    }

    first = client.post(
        "/api/v1/organizations",
        headers=auth["headers"],
        json=payload,
    )

    second = client.post(
        "/api/v1/organizations",
        headers=auth["headers"],
        json={
            "name": "Second Organization",
            "slug": slug,
        },
    )

    assert first.status_code == 201
    assert second.status_code == 409
    assert second.json()["error"]["code"] == "organization_slug_conflict"


def test_invalid_organization_slug(client):
    auth = register_and_login(client)

    response = client.post(
        "/api/v1/organizations",
        headers=auth["headers"],
        json={
            "name": "Invalid Organization",
            "slug": "Invalid Slug!",
        },
    )

    assert response.status_code == 422


def test_get_organization_requires_authentication(client):
    response = client.get("/api/v1/organizations/1")

    assert response.status_code == 401


def test_organization_access_allowed_for_owner(client):
    auth = register_and_login(client)

    creation = client.post(
        "/api/v1/organizations",
        headers=auth["headers"],
        json={
            "name": "Access Test Organization",
            "slug": f"access-{uuid4().hex[:12]}",
        },
    )

    assert creation.status_code == 201

    organization_id = creation.json()["id"]

    response = client.get(
        f"/api/v1/organizations/{organization_id}",
        headers=auth["headers"],
    )

    assert response.status_code == 200
    assert response.json()["id"] == organization_id


def test_organization_access_denied_for_non_member(client):
    owner_auth = register_and_login(client)
    other_auth = register_and_login(client)

    creation = client.post(
        "/api/v1/organizations",
        headers=owner_auth["headers"],
        json={
            "name": "Private Organization",
            "slug": f"private-{uuid4().hex[:12]}",
        },
    )

    assert creation.status_code == 201

    organization_id = creation.json()["id"]

    response = client.get(
        f"/api/v1/organizations/{organization_id}",
        headers=other_auth["headers"],
    )

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "organization_not_found"

def create_organization_for_test(client, auth):
    """Create an organization and return its ID."""

    response = client.post(
        "/api/v1/organizations",
        headers=auth["headers"],
        json={
            "name": "RBAC Update Organization",
            "slug": f"rbac-update-{uuid4().hex[:12]}",
        },
    )

    assert response.status_code == 201

    return response.json()["id"]


def test_update_organization_requires_authentication(client):
    response = client.patch(
        "/api/v1/organizations/1",
        json={"name": "Updated Organization"},
    )

    assert response.status_code == 401


@pytest.mark.parametrize("role", ["owner", "admin"])
def test_update_organization_allowed_for_owner_and_admin(
    client,
    db_session,
    role,
):
    auth = register_and_login(client)

    organization_id = create_organization_for_test(
        client,
        auth,
    )

    membership = db_session.scalar(
        select(OrganizationMembership).where(
            OrganizationMembership.organization_id == organization_id,
            OrganizationMembership.user_id == auth["user_id"],
        )
    )

    assert membership is not None

    membership.role = role
    db_session.flush()

    response = client.patch(
        f"/api/v1/organizations/{organization_id}",
        headers=auth["headers"],
        json={"name": f"Updated by {role}"},
    )

    assert response.status_code == 200
    assert response.json()["name"] == f"Updated by {role}"


@pytest.mark.parametrize("role", ["member", "viewer"])
def test_update_organization_denied_for_member_and_viewer(
    client,
    db_session,
    role,
):
    auth = register_and_login(client)

    organization_id = create_organization_for_test(
        client,
        auth,
    )

    membership = db_session.scalar(
        select(OrganizationMembership).where(
            OrganizationMembership.organization_id == organization_id,
            OrganizationMembership.user_id == auth["user_id"],
        )
    )

    assert membership is not None

    membership.role = role
    db_session.flush()

    response = client.patch(
        f"/api/v1/organizations/{organization_id}",
        headers=auth["headers"],
        json={"name": "Unauthorized Update"},
    )

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "insufficient_permissions"


def test_update_organization_denied_for_non_member(client):
    owner_auth = register_and_login(client)
    other_auth = register_and_login(client)

    organization_id = create_organization_for_test(
        client,
        owner_auth,
    )

    response = client.patch(
        f"/api/v1/organizations/{organization_id}",
        headers=other_auth["headers"],
        json={"name": "Unauthorized Update"},
    )

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "organization_not_found"

def test_update_organization_name_only(client):
    auth = register_and_login(client)
    organization_id = create_organization_for_test(client, auth)

    response = client.patch(
        f"/api/v1/organizations/{organization_id}",
        headers=auth["headers"],
        json={"name": "Updated Organization Name"},
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Updated Organization Name"


def test_update_organization_slug_only(client):
    auth = register_and_login(client)
    organization_id = create_organization_for_test(client, auth)

    new_slug = f"updated-{uuid4().hex[:12]}"

    response = client.patch(
        f"/api/v1/organizations/{organization_id}",
        headers=auth["headers"],
        json={"slug": new_slug},
    )

    assert response.status_code == 200
    assert response.json()["slug"] == new_slug


def test_update_organization_name_and_slug(client):
    auth = register_and_login(client)
    organization_id = create_organization_for_test(client, auth)

    new_name = "Completely Updated Organization"
    new_slug = f"complete-{uuid4().hex[:12]}"

    response = client.patch(
        f"/api/v1/organizations/{organization_id}",
        headers=auth["headers"],
        json={
            "name": new_name,
            "slug": new_slug,
        },
    )

    assert response.status_code == 200
    assert response.json()["name"] == new_name
    assert response.json()["slug"] == new_slug


def test_update_organization_duplicate_slug(client):
    auth = register_and_login(client)

    first_id = create_organization_for_test(client, auth)
    second_id = create_organization_for_test(client, auth)

    second = client.get(
        f"/api/v1/organizations/{second_id}",
        headers=auth["headers"],
    )

    existing_slug = second.json()["slug"]

    response = client.patch(
        f"/api/v1/organizations/{first_id}",
        headers=auth["headers"],
        json={"slug": existing_slug},
    )

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "organization_slug_conflict"

    # Verify the original organization remains unchanged.
    original = client.get(
        f"/api/v1/organizations/{first_id}",
        headers=auth["headers"],
    )

    assert original.status_code == 200
    assert original.json()["slug"] != existing_slug


def test_update_organization_rejects_empty_payload(client):
    auth = register_and_login(client)
    organization_id = create_organization_for_test(client, auth)

    response = client.patch(
        f"/api/v1/organizations/{organization_id}",
        headers=auth["headers"],
        json={},
    )

    assert response.status_code == 422


def test_update_organization_rejects_null_values(client):
    auth = register_and_login(client)
    organization_id = create_organization_for_test(client, auth)

    response = client.patch(
        f"/api/v1/organizations/{organization_id}",
        headers=auth["headers"],
        json={"name": None},
    )

    assert response.status_code == 422


def test_update_organization_rejects_invalid_slug(client):
    auth = register_and_login(client)
    organization_id = create_organization_for_test(client, auth)

    response = client.patch(
        f"/api/v1/organizations/{organization_id}",
        headers=auth["headers"],
        json={"slug": "Invalid Slug!"},
    )

    assert response.status_code == 422

def test_delete_organization_requires_authentication(client):
    response = client.delete("/api/v1/organizations/1")

    assert response.status_code == 401


def test_delete_organization_allowed_for_owner(
    client,
    db_session,
):
    auth = register_and_login(client)
    organization_id = create_organization_for_test(client, auth)

    response = client.delete(
        f"/api/v1/organizations/{organization_id}",
        headers=auth["headers"],
    )

    assert response.status_code == 204
    assert response.content == b""

    organization = db_session.get(
        Organization,
        organization_id,
    )

    membership = db_session.scalar(
        select(OrganizationMembership).where(
            OrganizationMembership.organization_id == organization_id,
        )
    )

    assert organization is None
    assert membership is None


@pytest.mark.parametrize(
    "role",
    ["admin", "member", "viewer"],
)
def test_delete_organization_denied_for_non_owner(
    client,
    db_session,
    role,
):
    auth = register_and_login(client)
    organization_id = create_organization_for_test(client, auth)

    membership = db_session.scalar(
        select(OrganizationMembership).where(
            OrganizationMembership.organization_id == organization_id,
            OrganizationMembership.user_id == auth["user_id"],
        )
    )

    assert membership is not None

    membership.role = role
    db_session.flush()

    response = client.delete(
        f"/api/v1/organizations/{organization_id}",
        headers=auth["headers"],
    )

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "insufficient_permissions"

    # Verify organization was not deleted.
    organization = db_session.get(
        Organization,
        organization_id,
    )

    assert organization is not None


def test_delete_organization_denied_for_non_member(client):
    owner_auth = register_and_login(client)
    other_auth = register_and_login(client)

    organization_id = create_organization_for_test(
        client,
        owner_auth,
    )

    response = client.delete(
        f"/api/v1/organizations/{organization_id}",
        headers=other_auth["headers"],
    )

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "organization_not_found"

# ============================================================
# ORGANIZATION MEMBER LIST TESTS
# ============================================================

def test_list_organization_members_requires_authentication(client):
    response = client.get("/api/v1/organizations/1/members")

    assert response.status_code == 401
    assert response.json()["error"]["code"] == "invalid_access_token"


@pytest.mark.parametrize("role", ["owner", "admin", "member", "viewer"])
def test_list_organization_members_allowed_for_all_roles(
    client,
    db_session,
    role,
):
    auth = register_and_login(client)
    organization_id = create_organization_for_test(client, auth)

    membership = db_session.scalar(
        select(OrganizationMembership).where(
            OrganizationMembership.organization_id == organization_id,
            OrganizationMembership.user_id == auth["user_id"],
        )
    )

    assert membership is not None

    membership.role = role
    db_session.flush()

    response = client.get(
        f"/api/v1/organizations/{organization_id}/members",
        headers=auth["headers"],
    )

    assert response.status_code == 200

    members = response.json()

    assert len(members) == 1
    assert members[0]["user_id"] == auth["user_id"]
    assert members[0]["role"] == role
    assert members[0]["email"] is not None
    assert members[0]["created_at"] is not None


def test_list_organization_members_denied_for_non_member(client):
    owner_auth = register_and_login(client)
    other_auth = register_and_login(client)

    organization_id = create_organization_for_test(client, owner_auth)

    response = client.get(
        f"/api/v1/organizations/{organization_id}/members",
        headers=other_auth["headers"],
    )

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "organization_not_found"


def test_list_organization_members_isolated_between_organizations(client):
    first_auth = register_and_login(client)
    second_auth = register_and_login(client)

    first_organization_id = create_organization_for_test(client, first_auth)
    second_organization_id = create_organization_for_test(client, second_auth)

    first_response = client.get(
        f"/api/v1/organizations/{first_organization_id}/members",
        headers=first_auth["headers"],
    )

    second_response = client.get(
        f"/api/v1/organizations/{second_organization_id}/members",
        headers=second_auth["headers"],
    )

    assert first_response.status_code == 200
    assert second_response.status_code == 200

    first_members = first_response.json()
    second_members = second_response.json()

    assert len(first_members) == 1
    assert len(second_members) == 1
    assert first_members[0]["user_id"] == first_auth["user_id"]
    assert second_members[0]["user_id"] == second_auth["user_id"]
    assert first_members[0]["user_id"] != second_members[0]["user_id"]


def test_list_organization_members_does_not_expose_sensitive_fields(client):
    auth = register_and_login(client)
    organization_id = create_organization_for_test(client, auth)

    response = client.get(
        f"/api/v1/organizations/{organization_id}/members",
        headers=auth["headers"],
    )

    assert response.status_code == 200

    member = response.json()[0]

    expected_fields = {
        "id",
        "user_id",
        "full_name",
        "email",
        "role",
        "created_at",
    }

    assert set(member.keys()) == expected_fields
    assert "hashed_password" not in member
    assert "is_superuser" not in member
    assert "is_verified" not in member


# ============================================================
# ADD ORGANIZATION MEMBER TESTS
# ============================================================

def test_add_organization_member_requires_authentication(client):
    response = client.post(
        "/api/v1/organizations/1/members",
        json={"email": "newuser@example.com"},
    )

    assert response.status_code == 401


def test_owner_can_add_existing_member(client, db_session):
    owner_auth = register_and_login(client)
    target_auth = register_and_login(client)

    organization_id = create_organization_for_test(
        client, owner_auth
    )
    target_user = db_session.get(User, target_auth["user_id"])

    response = client.post(
        f"/api/v1/organizations/{organization_id}/members",
        headers=owner_auth["headers"],
        json={"email": target_user.email},
    )

    assert response.status_code == 201

    data = response.json()
    assert data["user_id"] == target_user.id
    assert data["email"] == target_user.email
    assert data["role"] == "member"


def test_owner_can_assign_admin_role(client, db_session):
    owner_auth = register_and_login(client)
    target_auth = register_and_login(client)

    organization_id = create_organization_for_test(
        client, owner_auth
    )
    target_user = db_session.get(User, target_auth["user_id"])

    response = client.post(
        f"/api/v1/organizations/{organization_id}/members",
        headers=owner_auth["headers"],
        json={
            "email": target_user.email,
            "role": "admin",
        },
    )

    assert response.status_code == 201
    assert response.json()["role"] == "admin"


@pytest.mark.parametrize("role", ["member", "viewer"])
def test_owner_can_assign_member_or_viewer(
    client, db_session, role
):
    owner_auth = register_and_login(client)
    target_auth = register_and_login(client)

    organization_id = create_organization_for_test(
        client, owner_auth
    )
    target_user = db_session.get(User, target_auth["user_id"])

    response = client.post(
        f"/api/v1/organizations/{organization_id}/members",
        headers=owner_auth["headers"],
        json={
            "email": target_user.email,
            "role": role,
        },
    )

    assert response.status_code == 201
    assert response.json()["role"] == role


def test_admin_can_add_member(client, db_session):
    owner_auth = register_and_login(client)
    admin_auth = register_and_login(client)
    target_auth = register_and_login(client)

    organization_id = create_organization_for_test(
        client, owner_auth
    )


    db_session.add(
        OrganizationMembership(
            organization_id=organization_id,
            user_id=admin_auth["user_id"],
            role="admin",
        )
    )
    db_session.flush()

    target_user = db_session.get(User, target_auth["user_id"])

    response = client.post(
        f"/api/v1/organizations/{organization_id}/members",
        headers=admin_auth["headers"],
        json={"email": target_user.email},
    )

    assert response.status_code == 201
    assert response.json()["role"] == "member"


def test_owner_can_promote_member_to_admin(client, db_session):
    owner_auth = register_and_login(client)
    admin_auth = register_and_login(client)
    target_auth = register_and_login(client)

    organization_id = create_organization_for_test(
        client, owner_auth
    )

    db_session.add(
        OrganizationMembership(
            organization_id=organization_id,
            user_id=admin_auth["user_id"],
            role="admin",
        )
    )
    db_session.flush()

    target_user = db_session.get(User, target_auth["user_id"])

    response = client.post(
        f"/api/v1/organizations/{organization_id}/members",
        headers=admin_auth["headers"],
        json={
            "email": target_user.email,
            "role": "admin",
        },
    )

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "insufficient_permissions"


@pytest.mark.parametrize("role", ["member", "viewer"])
def test_member_and_viewer_cannot_add_members(
    client, db_session, role
):
    owner_auth = register_and_login(client)
    actor_auth = register_and_login(client)
    target_auth = register_and_login(client)

    organization_id = create_organization_for_test(
        client, owner_auth
    )

    db_session.add(
        OrganizationMembership(
            organization_id=organization_id,
            user_id=actor_auth["user_id"],
            role=role,
        )
    )
    db_session.flush()

    target_user = db_session.get(User, target_auth["user_id"])

    response = client.post(
        f"/api/v1/organizations/{organization_id}/members",
        headers=actor_auth["headers"],
        json={"email": target_user.email},
    )

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "insufficient_permissions"


def test_add_nonexistent_user_returns_404(client):
    owner_auth = register_and_login(client)
    organization_id = create_organization_for_test(
        client, owner_auth
    )

    response = client.post(
        f"/api/v1/organizations/{organization_id}/members",
        headers=owner_auth["headers"],
        json={"email": "missing-user@example.com"},
    )

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "user_not_found"


def test_add_duplicate_member_returns_409(client, db_session):
    owner_auth = register_and_login(client)
    target_auth = register_and_login(client)

    organization_id = create_organization_for_test(
        client, owner_auth
    )
    target_user = db_session.get(User, target_auth["user_id"])

    payload = {"email": target_user.email}
    url = f"/api/v1/organizations/{organization_id}/members"

    first = client.post(
        url,
        headers=owner_auth["headers"],
        json=payload,
    )
    second = client.post(
        url,
        headers=owner_auth["headers"],
        json=payload,
    )

    assert first.status_code == 201
    assert second.status_code == 409
    assert (
        second.json()["error"]["code"]
        == "organization_member_already_exists"
    )


def test_nonmember_cannot_add_members_to_organization(client, db_session):
    owner_auth = register_and_login(client)
    outsider_auth = register_and_login(client)
    target_auth = register_and_login(client)

    organization_id = create_organization_for_test(
        client, owner_auth
    )
    target_user = db_session.get(User, target_auth["user_id"])

    response = client.post(
        f"/api/v1/organizations/{organization_id}/members",
        headers=outsider_auth["headers"],
        json={"email": target_user.email},
    )

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "organization_not_found"


def test_owner_role_cannot_be_assigned_through_add_member(client):
    owner_auth = register_and_login(client)
    organization_id = create_organization_for_test(
        client, owner_auth
    )

    response = client.post(
        f"/api/v1/organizations/{organization_id}/members",
        headers=owner_auth["headers"],
        json={
            "email": "newuser@example.com",
            "role": "owner",
        },
    )

    assert response.status_code == 422


# ============================================================
# UPDATE ORGANIZATION MEMBER ROLE TESTS
# ============================================================

def test_update_member_role_requires_authentication(client):
    response = client.patch(
        "/api/v1/organizations/1/members/1",
        json={"role": "viewer"},
    )

    assert response.status_code == 401


def test_owner_can_update_member_role(client, db_session):
    owner_auth = register_and_login(client)
    target_auth = register_and_login(client)

    organization_id = create_organization_for_test(
        client, owner_auth
    )

    add_response = client.post(
        f"/api/v1/organizations/{organization_id}/members",
        headers=owner_auth["headers"],
        json={"email": f"target-{target_auth['user_id']}@example.com"},
    )

    # Use the registered target user's actual email.
    target_user = db_session.get(User, target_auth["user_id"])
    if add_response.status_code != 201:
        add_response = client.post(
            f"/api/v1/organizations/{organization_id}/members",
            headers=owner_auth["headers"],
            json={"email": target_user.email},
        )

    assert add_response.status_code == 201

    member_id = add_response.json()["id"]

    response = client.patch(
        f"/api/v1/organizations/{organization_id}/members/{member_id}",
        headers=owner_auth["headers"],
        json={"role": "viewer"},
    )

    assert response.status_code == 200
    assert response.json()["role"] == "viewer"
    assert response.json()["user_id"] == target_auth["user_id"]


def test_owner_can_promote_member_to_admin_role(client, db_session):
    owner_auth = register_and_login(client)
    target_auth = register_and_login(client)

    organization_id = create_organization_for_test(
        client, owner_auth
    )
    target_user = db_session.get(User, target_auth["user_id"])

    add_response = client.post(
        f"/api/v1/organizations/{organization_id}/members",
        headers=owner_auth["headers"],
        json={"email": target_user.email},
    )
    assert add_response.status_code == 201

    member_id = add_response.json()["id"]

    response = client.patch(
        f"/api/v1/organizations/{organization_id}/members/{member_id}",
        headers=owner_auth["headers"],
        json={"role": "admin"},
    )

    assert response.status_code == 200
    assert response.json()["role"] == "admin"


def test_admin_can_update_member_role(client, db_session):
    owner_auth = register_and_login(client)
    admin_auth = register_and_login(client)
    target_auth = register_and_login(client)

    organization_id = create_organization_for_test(
        client, owner_auth
    )

    admin_membership = OrganizationMembership(
        organization_id=organization_id,
        user_id=admin_auth["user_id"],
        role="admin",
    )
    db_session.add(admin_membership)
    db_session.flush()

    target_user = db_session.get(User, target_auth["user_id"])

    add_response = client.post(
        f"/api/v1/organizations/{organization_id}/members",
        headers=owner_auth["headers"],
        json={"email": target_user.email},
    )
    assert add_response.status_code == 201

    member_id = add_response.json()["id"]

    response = client.patch(
        f"/api/v1/organizations/{organization_id}/members/{member_id}",
        headers=admin_auth["headers"],
        json={"role": "viewer"},
    )

    assert response.status_code == 200
    assert response.json()["role"] == "viewer"

def test_admin_cannot_promote_member_to_admin(client, db_session):
    owner_auth = register_and_login(client)
    admin_auth = register_and_login(client)
    target_auth = register_and_login(client)

    organization_id = create_organization_for_test(
        client, owner_auth
    )

    db_session.add(
        OrganizationMembership(
            organization_id=organization_id,
            user_id=admin_auth["user_id"],
            role="admin",
        )
    )
    db_session.flush()

    target_user = db_session.get(User, target_auth["user_id"])

    add_response = client.post(
        f"/api/v1/organizations/{organization_id}/members",
        headers=owner_auth["headers"],
        json={"email": target_user.email},
    )
    assert add_response.status_code == 201

    member_id = add_response.json()["id"]

    response = client.patch(
        f"/api/v1/organizations/{organization_id}/members/{member_id}",
        headers=admin_auth["headers"],
        json={"role": "admin"},
    )

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "insufficient_permissions"


@pytest.mark.parametrize("role", ["member", "viewer"])
def test_member_and_viewer_cannot_update_roles(
    client, db_session, role
):
    owner_auth = register_and_login(client)
    actor_auth = register_and_login(client)
    target_auth = register_and_login(client)

    organization_id = create_organization_for_test(
        client, owner_auth
    )

    db_session.add(
        OrganizationMembership(
            organization_id=organization_id,
            user_id=actor_auth["user_id"],
            role=role,
        )
    )
    db_session.flush()

    target_user = db_session.get(User, target_auth["user_id"])

    add_response = client.post(
        f"/api/v1/organizations/{organization_id}/members",
        headers=owner_auth["headers"],
        json={"email": target_user.email},
    )
    assert add_response.status_code == 201

    member_id = add_response.json()["id"]

    response = client.patch(
        f"/api/v1/organizations/{organization_id}/members/{member_id}",
        headers=actor_auth["headers"],
        json={"role": "viewer"},
    )

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "insufficient_permissions"


def test_admin_cannot_change_own_role(client, db_session):
    owner_auth = register_and_login(client)
    admin_auth = register_and_login(client)

    organization_id = create_organization_for_test(
        client, owner_auth
    )

    admin_membership = OrganizationMembership(
        organization_id=organization_id,
        user_id=admin_auth["user_id"],
        role="admin",
    )
    db_session.add(admin_membership)
    db_session.flush()

    response = client.patch(
        f"/api/v1/organizations/{organization_id}/members/{admin_membership.id}",
        headers=admin_auth["headers"],
        json={"role": "viewer"},
    )

    assert response.status_code == 403
    assert (
        response.json()["error"]["code"]
        == "self_role_change_not_allowed"
    )


def test_admin_cannot_demote_organization_owner(client, db_session):
    owner_auth = register_and_login(client)
    admin_auth = register_and_login(client)

    organization_id = create_organization_for_test(
        client, owner_auth
    )

    owner_membership = db_session.scalar(
        select(OrganizationMembership).where(
            OrganizationMembership.organization_id == organization_id,
            OrganizationMembership.user_id == owner_auth["user_id"],
        )
    )

    db_session.add(
        OrganizationMembership(
            organization_id=organization_id,
            user_id=admin_auth["user_id"],
            role="admin",
        )
    )
    db_session.flush()

    response = client.patch(
        f"/api/v1/organizations/{organization_id}/members/{owner_membership.id}",
        headers=admin_auth["headers"],
        json={"role": "viewer"},
    )

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "owner_role_protected"


def test_update_nonexistent_member_returns_404(client):
    owner_auth = register_and_login(client)
    organization_id = create_organization_for_test(
        client, owner_auth
    )

    response = client.patch(
        f"/api/v1/organizations/{organization_id}/members/999999",
        headers=owner_auth["headers"],
        json={"role": "viewer"},
    )

    assert response.status_code == 404
    assert (
        response.json()["error"]["code"]
        == "organization_member_not_found"
    )


def test_nonmember_cannot_update_organization_member(client, db_session):
    owner_auth = register_and_login(client)
    outsider_auth = register_and_login(client)
    target_auth = register_and_login(client)

    organization_id = create_organization_for_test(
        client, owner_auth
    )
    target_user = db_session.get(User, target_auth["user_id"])

    add_response = client.post(
        f"/api/v1/organizations/{organization_id}/members",
        headers=owner_auth["headers"],
        json={"email": target_user.email},
    )
    assert add_response.status_code == 201

    member_id = add_response.json()["id"]

    response = client.patch(
        f"/api/v1/organizations/{organization_id}/members/{member_id}",
        headers=outsider_auth["headers"],
        json={"role": "viewer"},
    )

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "organization_not_found"


def test_cannot_update_member_from_another_organization(
    client, db_session
):
    first_owner = register_and_login(client)
    second_owner = register_and_login(client)

    first_org_id = create_organization_for_test(
        client, first_owner
    )
    second_org_id = create_organization_for_test(
        client, second_owner
    )

    second_membership = db_session.scalar(
        select(OrganizationMembership).where(
            OrganizationMembership.organization_id == second_org_id,
            OrganizationMembership.user_id == second_owner["user_id"],
        )
    )

    response = client.patch(
        f"/api/v1/organizations/{first_org_id}/members/{second_membership.id}",
        headers=first_owner["headers"],
        json={"role": "viewer"},
    )

    assert response.status_code == 404
    assert (
        response.json()["error"]["code"]
        == "organization_member_not_found"
    )


def test_owner_role_cannot_be_assigned_through_update(client):
    owner_auth = register_and_login(client)
    organization_id = create_organization_for_test(
        client, owner_auth
    )

    response = client.patch(
        f"/api/v1/organizations/{organization_id}/members/1",
        headers=owner_auth["headers"],
        json={"role": "owner"},
    )

    assert response.status_code == 422


# ============================================================
# ORGANIZATION MEMBER REMOVAL TESTS
# ============================================================


def test_remove_organization_member_requires_authentication(client):
    response = client.delete(
        "/api/v1/organizations/1/members/1"
    )

    assert response.status_code == 401


@pytest.mark.parametrize("role", ["admin", "member", "viewer"])
def test_owner_can_remove_organization_members(
    client, db_session, role
):
    owner_auth = register_and_login(client)
    target_auth = register_and_login(client)

    organization_id = create_organization_for_test(
        client, owner_auth
    )

    target_membership = OrganizationMembership(
        organization_id=organization_id,
        user_id=target_auth["user_id"],
        role=role,
    )
    db_session.add(target_membership)
    db_session.flush()

    member_id = target_membership.id

    response = client.delete(
        f"/api/v1/organizations/{organization_id}/members/{member_id}",
        headers=owner_auth["headers"],
    )

    assert response.status_code == 204
    assert response.content == b""

    assert db_session.get(
        OrganizationMembership, member_id
    ) is None


@pytest.mark.parametrize("role", ["member", "viewer"])
def test_admin_can_remove_member_and_viewer(
    client, db_session, role
):
    owner_auth = register_and_login(client)
    admin_auth = register_and_login(client)
    target_auth = register_and_login(client)

    organization_id = create_organization_for_test(
        client, owner_auth
    )

    admin_membership = OrganizationMembership(
        organization_id=organization_id,
        user_id=admin_auth["user_id"],
        role="admin",
    )
    target_membership = OrganizationMembership(
        organization_id=organization_id,
        user_id=target_auth["user_id"],
        role=role,
    )

    db_session.add_all([admin_membership, target_membership])
    db_session.flush()

    member_id = target_membership.id

    response = client.delete(
        f"/api/v1/organizations/{organization_id}/members/{member_id}",
        headers=admin_auth["headers"],
    )

    assert response.status_code == 204
    assert db_session.get(
        OrganizationMembership, member_id
    ) is None


def test_admin_cannot_remove_another_admin(client, db_session):
    owner_auth = register_and_login(client)
    admin_auth = register_and_login(client)
    target_admin_auth = register_and_login(client)

    organization_id = create_organization_for_test(
        client, owner_auth
    )

    admin_membership = OrganizationMembership(
        organization_id=organization_id,
        user_id=admin_auth["user_id"],
        role="admin",
    )
    target_membership = OrganizationMembership(
        organization_id=organization_id,
        user_id=target_admin_auth["user_id"],
        role="admin",
    )

    db_session.add_all([admin_membership, target_membership])
    db_session.flush()

    response = client.delete(
        f"/api/v1/organizations/{organization_id}/members/{target_membership.id}",
        headers=admin_auth["headers"],
    )

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "insufficient_permissions"


def test_admin_cannot_remove_organization_owner(client, db_session):
    owner_auth = register_and_login(client)
    admin_auth = register_and_login(client)

    organization_id = create_organization_for_test(
        client, owner_auth
    )

    owner_membership = db_session.scalar(
        select(OrganizationMembership).where(
            OrganizationMembership.organization_id == organization_id,
            OrganizationMembership.user_id == owner_auth["user_id"],
        )
    )

    db_session.add(
        OrganizationMembership(
            organization_id=organization_id,
            user_id=admin_auth["user_id"],
            role="admin",
        )
    )
    db_session.flush()

    response = client.delete(
        f"/api/v1/organizations/{organization_id}/members/{owner_membership.id}",
        headers=admin_auth["headers"],
    )

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "insufficient_permissions"


def test_owner_cannot_remove_themselves(client, db_session):
    owner_auth = register_and_login(client)
    organization_id = create_organization_for_test(
        client, owner_auth
    )

    owner_membership = db_session.scalar(
        select(OrganizationMembership).where(
            OrganizationMembership.organization_id == organization_id,
            OrganizationMembership.user_id == owner_auth["user_id"],
        )
    )

    response = client.delete(
        f"/api/v1/organizations/{organization_id}/members/{owner_membership.id}",
        headers=owner_auth["headers"],
    )

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "self_removal_not_allowed"


def test_admin_cannot_remove_themselves(client, db_session):
    owner_auth = register_and_login(client)
    admin_auth = register_and_login(client)

    organization_id = create_organization_for_test(
        client, owner_auth
    )

    admin_membership = OrganizationMembership(
        organization_id=organization_id,
        user_id=admin_auth["user_id"],
        role="admin",
    )
    db_session.add(admin_membership)
    db_session.flush()

    response = client.delete(
        f"/api/v1/organizations/{organization_id}/members/{admin_membership.id}",
        headers=admin_auth["headers"],
    )

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "self_removal_not_allowed"


def test_nonmember_cannot_remove_organization_member(
    client, db_session
):
    owner_auth = register_and_login(client)
    outsider_auth = register_and_login(client)
    target_auth = register_and_login(client)

    organization_id = create_organization_for_test(
        client, owner_auth
    )

    target_membership = OrganizationMembership(
        organization_id=organization_id,
        user_id=target_auth["user_id"],
        role="member",
    )
    db_session.add(target_membership)
    db_session.flush()

    response = client.delete(
        f"/api/v1/organizations/{organization_id}/members/{target_membership.id}",
        headers=outsider_auth["headers"],
    )

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "organization_not_found"


def test_cannot_remove_member_from_another_organization(
    client, db_session
):
    first_owner = register_and_login(client)
    second_owner = register_and_login(client)

    first_org_id = create_organization_for_test(
        client, first_owner
    )
    second_org_id = create_organization_for_test(
        client, second_owner
    )

    second_membership = db_session.scalar(
        select(OrganizationMembership).where(
            OrganizationMembership.organization_id == second_org_id,
            OrganizationMembership.user_id == second_owner["user_id"],
        )
    )

    response = client.delete(
        f"/api/v1/organizations/{first_org_id}/members/{second_membership.id}",
        headers=first_owner["headers"],
    )

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "organization_member_not_found"


def test_remove_nonexistent_organization_member_returns_404(client):
    owner_auth = register_and_login(client)
    organization_id = create_organization_for_test(
        client, owner_auth
    )

    response = client.delete(
        f"/api/v1/organizations/{organization_id}/members/999999",
        headers=owner_auth["headers"],
    )

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "organization_member_not_found"


# ============================================================
# ORGANIZATION OWNERSHIP TRANSFER TESTS
# ============================================================


def test_transfer_ownership_requires_authentication(client):
    response = client.post(
        "/api/v1/organizations/1/transfer-ownership",
        json={"new_owner_member_id": 2},
    )

    assert response.status_code == 401


def test_owner_can_transfer_organization_ownership(
    client, db_session
):
    owner_auth = register_and_login(client)
    new_owner_auth = register_and_login(client)

    organization_id = create_organization_for_test(
        client, owner_auth
    )

    old_owner = db_session.scalar(
        select(OrganizationMembership).where(
            OrganizationMembership.organization_id == organization_id,
            OrganizationMembership.user_id == owner_auth["user_id"],
        )
    )

    new_owner = OrganizationMembership(
        organization_id=organization_id,
        user_id=new_owner_auth["user_id"],
        role="member",
    )
    db_session.add(new_owner)
    db_session.flush()

    response = client.post(
        f"/api/v1/organizations/{organization_id}/transfer-ownership",
        headers=owner_auth["headers"],
        json={"new_owner_member_id": new_owner.id},
    )

    assert response.status_code == 200
    assert response.json()["id"] == new_owner.id
    assert response.json()["user_id"] == new_owner_auth["user_id"]
    assert response.json()["role"] == "owner"

    db_session.refresh(old_owner)
    db_session.refresh(new_owner)

    assert old_owner.role == "admin"
    assert new_owner.role == "owner"


    owners = db_session.scalars(
        select(OrganizationMembership).where(
            OrganizationMembership.organization_id == organization_id,
            OrganizationMembership.role == "owner",
        )
    ).all()

    assert len(owners) == 1
    assert owners[0].id == new_owner.id


@pytest.mark.parametrize("role", ["admin", "member", "viewer"])
def test_non_owner_cannot_transfer_organization_ownership(
    client, db_session, role
):
    owner_auth = register_and_login(client)
    requester_auth = register_and_login(client)
    target_auth = register_and_login(client)

    organization_id = create_organization_for_test(
        client, owner_auth
    )

    requester_membership = OrganizationMembership(
        organization_id=organization_id,
        user_id=requester_auth["user_id"],
        role=role,
    )
    target_membership = OrganizationMembership(
        organization_id=organization_id,
        user_id=target_auth["user_id"],
        role="member",
    )

    db_session.add_all([requester_membership, target_membership])
    db_session.flush()

    response = client.post(
        f"/api/v1/organizations/{organization_id}/transfer-ownership",
        headers=requester_auth["headers"],
        json={"new_owner_member_id": target_membership.id},
    )

    assert response.status_code == 403
    assert response.json()["error"]["code"] == "insufficient_permissions"

    db_session.refresh(target_membership)
    assert target_membership.role == "member"


def test_transfer_ownership_rejects_nonexistent_member(client):
    owner_auth = register_and_login(client)
    organization_id = create_organization_for_test(
        client, owner_auth
    )

    response = client.post(
        f"/api/v1/organizations/{organization_id}/transfer-ownership",
        headers=owner_auth["headers"],
        json={"new_owner_member_id": 999999},
    )

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "organization_member_not_found"


def test_transfer_ownership_rejects_member_from_another_organization(
    client, db_session
):
    first_owner = register_and_login(client)
    second_owner = register_and_login(client)

    first_org_id = create_organization_for_test(
        client, first_owner
    )
    second_org_id = create_organization_for_test(
        client, second_owner
    )

    second_membership = db_session.scalar(
        select(OrganizationMembership).where(
            OrganizationMembership.organization_id == second_org_id,
            OrganizationMembership.user_id == second_owner["user_id"],
        )
    )

    response = client.post(
        f"/api/v1/organizations/{first_org_id}/transfer-ownership",
        headers=first_owner["headers"],
        json={"new_owner_member_id": second_membership.id},
    )

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "organization_member_not_found"


def test_transfer_ownership_rejects_current_owner(client, db_session):
    owner_auth = register_and_login(client)
    organization_id = create_organization_for_test(
        client, owner_auth
    )

    owner_membership = db_session.scalar(
        select(OrganizationMembership).where(
            OrganizationMembership.organization_id == organization_id,
            OrganizationMembership.user_id == owner_auth["user_id"],
        )
    )

    response = client.post(
        f"/api/v1/organizations/{organization_id}/transfer-ownership",
        headers=owner_auth["headers"],
        json={"new_owner_member_id": owner_membership.id},
    )

    assert response.status_code == 409
    assert response.json()["error"]["code"] == "same_owner_transfer"

    db_session.refresh(owner_membership)
    assert owner_membership.role == "owner"


def test_transfer_ownership_rejects_invalid_member_id(client):
    owner_auth = register_and_login(client)
    organization_id = create_organization_for_test(
        client, owner_auth
    )

    response = client.post(
        f"/api/v1/organizations/{organization_id}/transfer-ownership",
        headers=owner_auth["headers"],
        json={"new_owner_member_id": 0},
    )

    assert response.status_code == 422
