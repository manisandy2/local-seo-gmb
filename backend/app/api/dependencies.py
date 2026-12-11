from fastapi import Depends
from fastapi.security import (
    HTTPAuthorizationCredentials,
    HTTPBearer,
)
from sqlalchemy.orm import Session

from app.core.errors import AppException
from app.core.tokens import decode_access_token
from app.db.dependencies import get_db
from app.models.user import User
from sqlalchemy import select

from app.models.organization_membership import OrganizationMembership

bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(
        bearer_scheme
    ),
    db: Session = Depends(get_db),
) -> User:
    """Authenticate the request and return the active user."""

    if credentials is None:
        raise AppException(
            status_code=401,
            code="invalid_access_token",
            message="Authentication is required.",
        )

    try:
        payload = decode_access_token(credentials.credentials)
        user_id = int(payload["sub"])

        if user_id <= 0:
            raise ValueError("Invalid user ID")

    except (ValueError, KeyError, TypeError):
        raise AppException(
            status_code=401,
            code="invalid_access_token",
            message="Invalid or expired access token.",
        ) from None

    user = db.get(User, user_id)

    if user is None:
        raise AppException(
            status_code=401,
            code="invalid_access_token",
            message="Invalid or expired access token.",
        )

    if not user.is_active:
        raise AppException(
            status_code=403,
            code="inactive_user",
            message="This account is inactive.",
        )

    return user



VALID_ORGANIZATION_ROLES = {
    "owner",
    "admin",
    "member",
    "viewer",
}


def get_current_membership(
    organization_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> OrganizationMembership:
    """
    Return the authenticated user's membership
    in the requested organization.

    Users without membership receive 404 to avoid
    disclosing another organization's existence.
    """

    membership = db.scalar(
        select(OrganizationMembership).where(
            OrganizationMembership.organization_id == organization_id,
            OrganizationMembership.user_id == current_user.id,
        )
    )

    if membership is None:
        raise AppException(
            status_code=404,
            code="organization_not_found",
            message="Organization not found.",
        )

    return membership


def require_roles(*allowed_roles: str):
    """
    Create a reusable dependency that checks
    organization membership roles.
    """

    if not allowed_roles:
        raise ValueError("At least one role must be specified.")

    invalid_roles = set(allowed_roles) - VALID_ORGANIZATION_ROLES

    if invalid_roles:
        raise ValueError(
            f"Invalid organization roles: {sorted(invalid_roles)}"
        )

    def role_checker(
        membership: OrganizationMembership = Depends(
            get_current_membership
        ),
    ) -> OrganizationMembership:
        if membership.role not in allowed_roles:
            raise AppException(
                status_code=403,
                code="insufficient_permissions",
                message="You do not have permission to perform this action.",
            )

        return membership

    return role_checker
