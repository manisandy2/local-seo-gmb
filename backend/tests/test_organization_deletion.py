from uuid import uuid4

from sqlalchemy import select

from app.models.organization import Organization
from app.models.organization_membership import OrganizationMembership
from app.models.user import User
from app.services.organization_service import delete_organization


def test_delete_organization_removes_organization_and_memberships(
    db_session,
):
    user = User(
        email=f"delete-{uuid4().hex}@example.com",
        hashed_password="test-hash",
        full_name="Delete Test User",
    )

    organization = Organization(
        name="Delete Test Organization",
        slug=f"delete-{uuid4().hex[:12]}",
    )

    db_session.add_all([user, organization])
    db_session.flush()

    membership = OrganizationMembership(
        organization_id=organization.id,
        user_id=user.id,
        role="owner",
    )

    db_session.add(membership)
    db_session.flush()

    organization_id = organization.id
    user_id = user.id

    delete_organization(db_session, organization)

    deleted_organization = db_session.get(
        Organization,
        organization_id,
    )

    remaining_membership = db_session.scalar(
        select(OrganizationMembership).where(
            OrganizationMembership.organization_id == organization_id,
        )
    )

    existing_user = db_session.get(User, user_id)

    assert deleted_organization is None
    assert remaining_membership is None
    assert existing_user is not None