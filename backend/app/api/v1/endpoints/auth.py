from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.db.dependencies import get_db
from app.schemas.user import UserRegister, UserResponse
from app.services.user_service import register_user


router = APIRouter(prefix="/auth")


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Authentication"],
)
def register(
    payload: UserRegister,
    db: Session = Depends(get_db),
) -> UserResponse:
    user = register_user(db, payload)

    return UserResponse.model_validate(user)
