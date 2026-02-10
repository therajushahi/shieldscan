from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordRequestForm

from app.api.v1.deps import CurrentUser, DbSession, oauth2_scheme
from app.core.limiter import limiter
from app.core.security import decode_token
from app.core.token_blacklist import blacklist_token
from app.schemas.auth import LoginRequest, RefreshTokenRequest, Token
from app.schemas.user import UserCreate, UserProfileResponse, UserResponse
from app.services.auth import AuthService
from app.services.user import UserService

router = APIRouter()

_SAFE_AUTH_ERRORS = {
    "Account temporarily locked due to too many failed attempts",
}


def _sanitize_auth_error(error: ValueError) -> str:
    msg = str(error)
    return msg if msg in _SAFE_AUTH_ERRORS else "Authentication failed"


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
@limiter.limit("3/minute")
async def register(
    request: Request,
    user_in: UserCreate,
    db: DbSession,
):
    user_service = UserService(db)
    existing_user = await user_service.get_by_email(user_in.email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered",
        )
    user = await user_service.create(user_in)
    return user


@router.post("/login", response_model=Token)
@limiter.limit("5/minute")
async def login(
    request: Request,
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: DbSession = None,
):
    auth_service = AuthService(db)
    try:
        token = await auth_service.login(
            email=form_data.username,
            password=form_data.password,
            ip_address=request.client.host if request.client else None,
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=_sanitize_auth_error(e),
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return token


@router.post("/login/json", response_model=Token)
@limiter.limit("5/minute")
async def login_json(
    request: Request,
    login_request: LoginRequest,
    db: DbSession,
):
    auth_service = AuthService(db)
    try:
        token = await auth_service.login(
            email=login_request.email,
            password=login_request.password,
            ip_address=request.client.host if request.client else None,
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=_sanitize_auth_error(e),
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return token


@router.post("/refresh", response_model=Token)
@limiter.limit("10/minute")
async def refresh_token(
    request: Request,
    refresh_request: RefreshTokenRequest,
    db: DbSession,
):
    auth_service = AuthService(db)
    token = await auth_service.refresh_tokens(refresh_request.refresh_token)
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return token


@router.get("/me", response_model=UserProfileResponse)
async def get_current_user_profile(current_user: CurrentUser):
    return UserProfileResponse(
        id=current_user.id,
        email=current_user.email,
        full_name=current_user.full_name,
        tier=current_user.tier,
        is_pro=current_user.is_pro,
        created_at=current_user.created_at,
    )


@router.post("/logout")
async def logout(
    current_user: CurrentUser,
    token: str = Depends(oauth2_scheme),
):
    try:
        payload = decode_token(token)
        jti = payload.get("jti")
        if jti:
            exp = payload.get("exp", 0)
            ttl = max(int(exp - datetime.now(timezone.utc).timestamp()), 0)
            await blacklist_token(jti, ttl_seconds=ttl if ttl > 0 else 3600)
    except Exception:
        pass
    return {"message": "Logged out successfully"}
