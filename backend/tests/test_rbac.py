
from uuid import uuid4

import pytest

from app.api.dependencies import (
    get_current_membership,
    require_roles,
)
from app.core.errors import AppException
from app.models.organization import Organization
from app.models.organization_membership import OrganizationMembership
from app.models.user import User


def create_test_membership(db_session, role="owner"):
    user = User(
        email=f"rbac-{uuid4().hex}@example.com",
        hashed_password="test-hash",
        full_name="RBAC Test User",
    )

    organization = Organization(
        name="RBAC Test Organization",
        slug=f"rbac-{uuid4().hex[:12]}",
    )

    db_session.add_all([user, organization])
    db_session.flush()

    membership = OrganizationMembership(
        organization_id=organization.id,
        user_id=user.id,
        role=role,
    )

    db_session.add(membership)
    db_session.flush()

    return user, organization, membership


@pytest.mark.parametrize(
    "role",
    ["owner", "admin", "member", "viewer"],
)
def test_get_current_membership_success(db_session, role):
    user, organization, membership = create_test_membership(
        db_session,
        role=role,
    )

    result = get_current_membership(
        organization_id=organization.id,
        current_user=user,
        db=db_session,
    )

    assert result.id == membership.id
    assert result.organization_id == organization.id
    assert result.user_id == user.id
    assert result.role == role


def test_non_member_organization_access_denied(db_session):
    user, organization, _ = create_test_membership(db_session)

    other_user = User(
        email=f"nonmember-{uuid4().hex}@example.com",
        hashed_password="test-hash",
    )

    db_session.add(other_user)
    db_session.flush()

    with pytest.raises(AppException) as exc:
        get_current_membership(
            organization_id=organization.id,
            current_user=other_user,
            db=db_session,
        )

    assert exc.value.status_code == 404
    assert exc.value.code == "organization_not_found"


@pytest.mark.parametrize(
    "role",
    ["owner", "admin"],
)
def test_require_admin_roles_allowed(db_session, role):
    _, _, membership = create_test_membership(
        db_session,
        role=role,
    )

    checker = require_roles("owner", "admin")

    result = checker(membership=membership)

    assert result.id == membership.id


@pytest.mark.parametrize(
    "role",
    ["member", "viewer"],
)
def test_require_admin_roles_denied(db_session, role):
    _, _, membership = create_test_membership(
        db_session,
        role=role,
    )

    checker = require_roles("owner", "admin")

    with pytest.raises(AppException) as exc:
        checker(membership=membership)

    assert exc.value.status_code == 403
    assert exc.value.code == "insufficient_permissions"


def test_require_owner_role(db_session):
    _, _, membership = create_test_membership(
        db_session,
        role="owner",
    )

    checker = require_roles("owner")

    result = checker(membership=membership)

    assert result.role == "owner"


def test_admin_cannot_access_owner_only_operation(db_session):
    _, _, membership = create_test_membership(
        db_session,
        role="admin",
    )

    checker = require_roles("owner")

    with pytest.raises(AppException) as exc:
        checker(membership=membership)

    assert exc.value.status_code == 403


@pytest.mark.parametrize(
    "roles",
    [
        (),
        ("superadmin",),
    ],
)
def test_invalid_role_configuration_rejected(roles):
    with pytest.raises(ValueError):
        require_roles(*roles)
