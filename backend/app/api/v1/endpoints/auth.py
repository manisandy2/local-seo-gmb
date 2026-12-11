from fastapi import APIRouter, Cookie, Depends, Response, status
from sqlalchemy.orm import Session
from app.core.errors import AppException
from app.api.dependencies import get_current_user
from app.models.user import User
from app.core.config import settings
from app.core.tokens import create_access_token
from app.db.dependencies import get_db
from app.schemas.user import (
    TokenResponse,
    UserLogin,
    UserRegister,
    UserResponse,
)
from app.services.auth_service import authenticate_user
from app.services.refresh_token_service import (
    issue_refresh_token,
    revoke_refresh_token,
    rotate_refresh_token,
)
from app.services.user_service import register_user


router = APIRouter(prefix="/auth")


def set_refresh_cookie(response: Response, token: str) -> None:
    response.set_cookie(
        key=settings.refresh_cookie_name,
        value=token,
        max_age=settings.refresh_token_expire_days * 24 * 60 * 60,
        path=f"{settings.api_v1_prefix}/auth",
        secure=settings.refresh_cookie_secure,
        httponly=True,
        samesite=settings.refresh_cookie_samesite,
    )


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
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK,
    tags=["Authentication"],
)
def login(
    payload: UserLogin,
    response: Response,
    db: Session = Depends(get_db),
) -> TokenResponse:
    user = authenticate_user(db, payload)

    access_token = create_access_token(
        subject=str(user.id),
    )

    refresh_token = issue_refresh_token(
        db=db,
        user_id=user.id,
    )

    set_refresh_cookie(response, refresh_token)

    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        expires_in=settings.access_token_expire_minutes * 60,
        user=UserResponse.model_validate(user),
    )

@router.post(
    "/refresh",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK,
    tags=["Authentication"],
)
def refresh(
    response: Response,
    refresh_token: str | None = Cookie(
        default=None,
        alias=settings.refresh_cookie_name,
    ),
    db: Session = Depends(get_db),
) -> TokenResponse:
    if not refresh_token:
        raise AppException(
            status_code=401,
            code="invalid_refresh_token",
            message="Invalid or expired refresh token.",
        )

    new_refresh_token, user = rotate_refresh_token(
        db=db,
        raw_token=refresh_token,
    )

    access_token = create_access_token(
        subject=str(user.id),
    )

    set_refresh_cookie(response, new_refresh_token)

    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        expires_in=settings.access_token_expire_minutes * 60,
        user=UserResponse.model_validate(user),
    )


@router.post(
    "/logout",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Authentication"],
)
def logout(
    response: Response,
    refresh_token: str | None = Cookie(
        default=None,
        alias=settings.refresh_cookie_name,
    ),
    db: Session = Depends(get_db),
) -> Response:
    if refresh_token:
        revoke_refresh_token(
            db=db,
            raw_token=refresh_token,
        )

    response.delete_cookie(
        key=settings.refresh_cookie_name,
        path=f"{settings.api_v1_prefix}/auth",
        secure=settings.refresh_cookie_secure,
        httponly=True,
        samesite=settings.refresh_cookie_samesite,
    )

    response.status_code = status.HTTP_204_NO_CONTENT

    return response

@router.get(
    "/me",
    response_model=UserResponse,
    status_code=status.HTTP_200_OK,
    tags=["Authentication"],
)
def get_me(
    current_user: User = Depends(get_current_user),
) -> UserResponse:
    return UserResponse.model_validate(current_user)