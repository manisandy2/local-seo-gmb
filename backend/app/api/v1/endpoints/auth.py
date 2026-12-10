from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.db.dependencies import get_db
from app.schemas.user import UserLogin, UserRegister, UserResponse
from app.services.auth_service import authenticate_user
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


@router.post(
    "/login",
    response_model=UserResponse,
    status_code=status.HTTP_200_OK,
    tags=["Authentication"],
)
def login(
    payload: UserLogin,
    db: Session = Depends(get_db),
) -> UserResponse:
    user = authenticate_user(db, payload)

    return UserResponse.model_validate(user)