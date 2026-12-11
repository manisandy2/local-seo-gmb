
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.dependencies import (
    get_current_membership,
    get_current_user,
    require_roles,
)
from app.core.errors import AppException
from app.db.dependencies import get_db
from app.models.organization import Organization
from app.models.organization_membership import OrganizationMembership
from app.models.user import User
from app.schemas.organization import (
    OrganizationCreate,
    OrganizationMemberCreate,
    OrganizationMemberResponse,
    OrganizationMemberUpdate,
    OrganizationOwnershipTransfer,
    OrganizationResponse,
    OrganizationUpdate,
)
from app.services.organization_service import (
    add_organization_member,
    create_organization,
    delete_organization,
    list_organization_members,
    remove_organization_member,
    transfer_organization_ownership,
    update_organization,
    update_organization_member_role,
)

router = APIRouter()


@router.post(
    "/organizations",
    response_model=OrganizationResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Organizations"],
)
def create_organization_endpoint(
    payload: OrganizationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> Organization:
    """Create an organization for the authenticated user."""

    return create_organization(
        db=db,
        user=current_user,
        payload=payload,
    )


@router.get(
    "/organizations/{organization_id}",
    response_model=OrganizationResponse,
    status_code=status.HTTP_200_OK,
    tags=["Organizations"],
)
def get_organization_endpoint(
    organization_id: int,
    db: Session = Depends(get_db),
    membership: OrganizationMembership = Depends(
        get_current_membership
    ),
) -> Organization:
    """Return an organization accessible to the current user."""

    organization = db.get(Organization, membership.organization_id)

    return organization

@router.patch(
    "/organizations/{organization_id}",
    response_model=OrganizationResponse,
    status_code=status.HTTP_200_OK,
    tags=["Organizations"],
)
def update_organization_endpoint(
    organization_id: int,
    payload: OrganizationUpdate,
    db: Session = Depends(get_db),
    membership: OrganizationMembership = Depends(
        require_roles("owner", "admin")
    ),
) -> Organization:
    """Update organization details for authorized members."""

    organization = db.get(
        Organization,
        membership.organization_id,
    )

    return update_organization(
        db=db,
        organization=organization,
        payload=payload,
    )

@router.delete(
    "/organizations/{organization_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Organizations"],
)
def delete_organization_endpoint(
    organization_id: int,
    db: Session = Depends(get_db),
    membership: OrganizationMembership = Depends(
        require_roles("owner")
    ),
) -> None:
    """Delete an organization. Only its owner can perform this action."""

    organization = db.get(
        Organization,
        membership.organization_id,
    )

    delete_organization(
        db=db,
        organization=organization,
    )

@router.get(
    "/organizations/{organization_id}/members",
    response_model=list[OrganizationMemberResponse],
    status_code=status.HTTP_200_OK,
    tags=["Organizations"],
)
def list_organization_members_endpoint(
    organization_id: int,
    db: Session = Depends(get_db),
    membership: OrganizationMembership = Depends(
        get_current_membership
    ),
) -> list[OrganizationMemberResponse]:
    """
    List all members of an organization.

    All organization members can view the member list.
    Non-members receive 404.
    """

    return list_organization_members(
        db=db,
        organization_id=membership.organization_id,
    )


@router.post(
    "/organizations/{organization_id}/members",
    response_model=OrganizationMemberResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Organizations"],
)
def add_organization_member_endpoint(
    organization_id: int,
    payload: OrganizationMemberCreate,
    db: Session = Depends(get_db),
    membership: OrganizationMembership = Depends(
        require_roles("owner", "admin")
    ),
) -> OrganizationMemberResponse:
    """Add an existing user to an organization."""

    if payload.role == "admin" and membership.role != "owner":
        raise AppException(
            status_code=403,
            code="insufficient_permissions",
            message="Only the organization owner can assign the admin role.",
        )

    return add_organization_member(
        db=db,
        organization_id=membership.organization_id,
        payload=payload,
    )

@router.patch(
    "/organizations/{organization_id}/members/{member_id}",
    response_model=OrganizationMemberResponse,
    status_code=status.HTTP_200_OK,
    tags=["Organizations"],
)
def update_organization_member_role_endpoint(
    organization_id: int,
    member_id: int,
    payload: OrganizationMemberUpdate,
    db: Session = Depends(get_db),
    membership: OrganizationMembership = Depends(
        require_roles("owner", "admin")
    ),
) -> OrganizationMemberResponse:
    """Update a member's role within an organization."""

    if member_id == membership.id:
        raise AppException(
            status_code=403,
            code="self_role_change_not_allowed",
            message="You cannot change your own organization role.",
        )

    if payload.role == "admin" and membership.role != "owner":
        raise AppException(
            status_code=403,
            code="insufficient_permissions",
            message="Only the organization owner can assign the admin role.",
        )

    return update_organization_member_role(
        db=db,
        organization_id=membership.organization_id,
        member_id=member_id,
        payload=payload,
    )

@router.delete(
    "/organizations/{organization_id}/members/{member_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Organizations"],
)
def remove_organization_member_endpoint(
    organization_id: int,
    member_id: int,
    db: Session = Depends(get_db),
    membership: OrganizationMembership = Depends(
        require_roles("owner", "admin")
    ),
) -> None:
    """Remove a member from the organization."""

    # Prevent users from removing themselves.
    if member_id == membership.id:
        raise AppException(
            status_code=403,
            code="self_removal_not_allowed",
            message="You cannot remove yourself from the organization.",
        )

    target_membership = db.get(
        OrganizationMembership,
        member_id,
    )

    # Admins can remove members and viewers, but not other admins.
    if (
        target_membership is not None
        and target_membership.organization_id == membership.organization_id
        and membership.role == "admin"
        and target_membership.role in ("admin", "owner")
    ):
        raise AppException(
            status_code=403,
            code="insufficient_permissions",
            message="Admins can only remove members and viewers.",
        )

    remove_organization_member(
        db=db,
        organization_id=membership.organization_id,
        member_id=member_id,
    )

@router.post(
    "/organizations/{organization_id}/transfer-ownership",
    response_model=OrganizationMemberResponse,
    status_code=status.HTTP_200_OK,
    tags=["Organizations"],
)
def transfer_organization_ownership_endpoint(
    organization_id: int,
    payload: OrganizationOwnershipTransfer,
    db: Session = Depends(get_db),
    membership: OrganizationMembership = Depends(
        require_roles("owner")
    ),
) -> OrganizationMemberResponse:
    """Transfer organization ownership to an existing member."""

    return transfer_organization_ownership(
        db=db,
        organization_id=membership.organization_id,
        new_owner_member_id=payload.new_owner_member_id,
    )