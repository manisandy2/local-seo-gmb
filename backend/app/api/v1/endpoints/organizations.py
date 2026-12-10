from fastapi import APIRouter, Depends, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.errors import AppException
from app.db.dependencies import get_db
from app.models.organization import Organization
from app.schemas.organization import (
    OrganizationCreate,
    OrganizationResponse,
)

router = APIRouter()


@router.post(
    "/organizations",
    response_model=OrganizationResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Organizations"],
)
def create_organization(
    payload: OrganizationCreate,
    db: Session = Depends(get_db),
):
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

    db.add(organization)

    try:
        db.commit()
        db.refresh(organization)
    except IntegrityError:
        db.rollback()
        raise AppException(
            status_code=409,
            code="organization_slug_conflict",
            message="Organization slug already exists",
        ) from None

    return organization
