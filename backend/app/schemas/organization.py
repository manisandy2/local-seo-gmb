from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, model_validator
from typing import Literal
from pydantic import EmailStr

class OrganizationCreate(BaseModel):
    name: str = Field(min_length=2, max_length=150)

    slug: str = Field(
        min_length=2,
        max_length=100,
        pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$",
    )


class OrganizationUpdate(BaseModel):
    name: str | None = Field(
        default=None,
        min_length=2,
        max_length=150,
    )

    slug: str | None = Field(
        default=None,
        min_length=2,
        max_length=100,
        pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$",
    )

    @model_validator(mode="after")
    def validate_update_fields(self):
        if not self.model_fields_set:
            raise ValueError("At least one field must be provided.")

        if any(
            getattr(self, field) is None
            for field in self.model_fields_set
        ):
            raise ValueError("Update fields cannot be null.")

        return self


class OrganizationResponse(BaseModel):
    id: int
    name: str
    slug: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class OrganizationMemberResponse(BaseModel):
    id: int
    user_id: int
    full_name: str | None
    email: str
    role: Literal["owner", "admin", "member", "viewer"]
    created_at: datetime

class OrganizationMemberCreate(BaseModel):
    email: EmailStr

    role: Literal["admin", "member", "viewer"] = "member"


class OrganizationMemberUpdate(BaseModel):
    role: Literal["admin", "member", "viewer"]

class OrganizationOwnershipTransfer(BaseModel):
    new_owner_member_id: int = Field(gt=0)