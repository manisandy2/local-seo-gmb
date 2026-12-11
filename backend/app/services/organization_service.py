from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.errors import AppException
from app.models.organization import Organization
from app.models.organization_membership import OrganizationMembership
from app.models.user import User
from app.schemas.organization import (
    OrganizationCreate,
    OrganizationMemberCreate,
    OrganizationMemberResponse,
    OrganizationMemberUpdate,
    OrganizationUpdate,
)

def create_organization(
    db: Session,
    user: User,
    payload: OrganizationCreate,
) -> Organization:
    """
    Create an organization and assign its creator as the owner.
    """

    existing = db.scalar(
        select(Organization).where(
            Organization.slug == payload.slug
        )
    )

    if existing:
        raise AppException(
            status_code=409,
            code="organization_slug_conflict",
            message="Organization slug already exists",
        )

    organization = Organization(
        name=payload.name,
        slug=payload.slug,
    )

    try:
        db.add(organization)
        db.flush()

        membership = OrganizationMembership(
            organization_id=organization.id,
            user_id=user.id,
            role="owner",
        )

        db.add(membership)

        db.commit()
        db.refresh(organization)

    except IntegrityError:
        db.rollback()

        raise AppException(
            status_code=409,
            code="organization_creation_conflict",
            message="Organization could not be created due to a database conflict.",
        ) from None

    except Exception:
        db.rollback()
        raise

    return organization


def update_organization(
    db: Session,
    organization: Organization,
    payload: OrganizationUpdate,
) -> Organization:
    """
    Update organization details.

    Only fields explicitly supplied in the request are updated.
    """

    update_data = payload.model_dump(exclude_unset=True)

    if "slug" in update_data:
        existing = db.scalar(
            select(Organization).where(
                Organization.slug == update_data["slug"],
                Organization.id != organization.id,
            )
        )

        if existing:
            raise AppException(
                status_code=409,
                code="organization_slug_conflict",
                message="Organization slug already exists.",
            )

    try:
        for field, value in update_data.items():
            setattr(organization, field, value)

        db.commit()
        db.refresh(organization)

    except IntegrityError:
        db.rollback()

        raise AppException(
            status_code=409,
            code="organization_update_conflict",
            message="Organization could not be updated due to a database conflict.",
        ) from None

    except Exception:
        db.rollback()
        raise

    return organization

def delete_organization(
    db: Session,
    organization: Organization,
) -> None:
    """
    Delete an organization.

    Associated memberships are deleted through
    the database ON DELETE CASCADE constraint.
    """

    try:
        db.delete(organization)
        db.commit()

    except Exception:
        db.rollback()
        raise


def list_organization_members(
    db: Session,
    organization_id: int,
) -> list[OrganizationMemberResponse]:
    """
    Return all members belonging to an organization.
    Only explicitly selected, safe user fields are returned.
    """

    results = db.execute(
        select(
            OrganizationMembership,
            User,
        )
        .join(
            User,
            User.id == OrganizationMembership.user_id,
        )
        .where(
            OrganizationMembership.organization_id == organization_id,
        )
        .order_by(
            OrganizationMembership.created_at.asc(),
            OrganizationMembership.id.asc(),
        )
    ).all()

    return [
        OrganizationMemberResponse(
            id=membership.id,
            user_id=user.id,
            full_name=user.full_name,
            email=user.email,
            role=membership.role,
            created_at=membership.created_at,
        )
        for membership, user in results
    ]

def add_organization_member(
    db: Session,
    organization_id: int,
    payload: OrganizationMemberCreate,
) -> OrganizationMemberResponse:
    """
    Add an existing user to an organization.
    """

    user = db.scalar(
        select(User).where(
            User.email == str(payload.email).lower(),
        )
    )

    if user is None:
        raise AppException(
            status_code=404,
            code="user_not_found",
            message="User not found.",
        )

    existing_membership = db.scalar(
        select(OrganizationMembership).where(
            OrganizationMembership.organization_id == organization_id,
            OrganizationMembership.user_id == user.id,
        )
    )

    if existing_membership is not None:
        raise AppException(
            status_code=409,
            code="organization_member_already_exists",
            message="User is already a member of this organization.",
        )

    membership = OrganizationMembership(
        organization_id=organization_id,
        user_id=user.id,
        role=payload.role,
    )

    try:
        db.add(membership)
        db.commit()
        db.refresh(membership)

    except IntegrityError:
        db.rollback()
        raise AppException(
            status_code=409,
            code="organization_member_conflict",
            message="Could not add the organization member.",
        ) from None

    except Exception:
        db.rollback()
        raise

    return OrganizationMemberResponse(
        id=membership.id,
        user_id=user.id,
        full_name=user.full_name,
        email=user.email,
        role=membership.role,
        created_at=membership.created_at,
    )

def update_organization_member_role(
    db: Session,
    organization_id: int,
    member_id: int,
    payload: OrganizationMemberUpdate,
) -> OrganizationMemberResponse:
    """
    Update an organization's member role.

    Ownership cannot be changed through this operation.
    """

    membership = db.scalar(
        select(OrganizationMembership).where(
            OrganizationMembership.id == member_id,
            OrganizationMembership.organization_id == organization_id,
        )
    )

    if membership is None:
        raise AppException(
            status_code=404,
            code="organization_member_not_found",
            message="Organization member not found.",
        )

    if membership.role == "owner":
        raise AppException(
            status_code=409,
            code="owner_role_protected",
            message="Transfer ownership before changing the owner's role.",
        )

    user = db.get(User, membership.user_id)

    try:
        membership.role = payload.role
        db.commit()
        db.refresh(membership)

    except IntegrityError:
        db.rollback()
        raise AppException(
            status_code=409,
            code="organization_member_update_conflict",
            message="Could not update the organization member role.",
        ) from None

    except Exception:
        db.rollback()
        raise

    return OrganizationMemberResponse(
        id=membership.id,
        user_id=user.id,
        full_name=user.full_name,
        email=user.email,
        role=membership.role,
        created_at=membership.created_at,
    )


def remove_organization_member(
    db: Session,
    organization_id: int,
    member_id: int,
) -> None:
    """
    Remove a member from an organization.

    Organization owners cannot be removed through this operation.
    """

    membership = db.scalar(
        select(OrganizationMembership).where(
            OrganizationMembership.id == member_id,
            OrganizationMembership.organization_id == organization_id,
        )
    )

    if membership is None:
        raise AppException(
            status_code=404,
            code="organization_member_not_found",
            message="Organization member not found.",
        )

    if membership.role == "owner":
        raise AppException(
            status_code=409,
            code="owner_removal_protected",
            message="Transfer ownership before removing the organization owner.",
        )

    try:
        db.delete(membership)
        db.commit()

    except Exception:
        db.rollback()
        raise

def transfer_organization_ownership(
    db: Session,
    organization_id: int,
    new_owner_member_id: int,
) -> OrganizationMemberResponse:
    """
    Transfer organization ownership to an existing member.

    The current owner becomes an admin.
    Both role changes happen in one transaction.
    """

    memberships = db.scalars(
        select(OrganizationMembership)
        .where(
            OrganizationMembership.organization_id == organization_id,
        )
        .order_by(OrganizationMembership.id)
        .with_for_update()
    ).all()

    current_owner = next(
        (item for item in memberships if item.role == "owner"),
        None,
    )

    if current_owner is None:
        raise AppException(
            status_code=409,
            code="organization_owner_not_found",
            message="Organization owner could not be found.",
        )

    new_owner = next(
        (
            item
            for item in memberships
            if item.id == new_owner_member_id
        ),
        None,
    )

    if new_owner is None:
        raise AppException(
            status_code=404,
            code="organization_member_not_found",
            message="New owner must be an existing organization member.",
        )

    if new_owner.id == current_owner.id:
        raise AppException(
            status_code=409,
            code="same_owner_transfer",
            message="The selected member is already the organization owner.",
        )

    user = db.get(User, new_owner.user_id)

    try:
        # Release the unique owner constraint first.
        current_owner.role = "admin"
        db.flush()

        # Assign ownership to the selected member.
        new_owner.role = "owner"

        db.commit()
        db.refresh(new_owner)

    except IntegrityError:
        db.rollback()
        raise AppException(
            status_code=409,
            code="ownership_transfer_conflict",
            message="Could not transfer organization ownership.",
        ) from None

    except Exception:
        db.rollback()
        raise

    return OrganizationMemberResponse(
        id=new_owner.id,
        user_id=user.id,
        full_name=user.full_name,
        email=user.email,
        role=new_owner.role,
        created_at=new_owner.created_at,
    )