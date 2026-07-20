"""
Endpoints خاصة بالـ Authentication.

* POST /auth/register — إنشاء حساب جديد.
* POST /auth/login    — تسجيل الدخول.
* GET  /auth/me        — بيانات المستخدم الحالي (محمي بـ JWT).
"""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from api.deps import get_current_user
from database.session import get_db
from models.user import User
from schemas.auth import TokenResponse, UserLoginRequest, UserRegisterRequest, UserResponse
from services.auth_service import AuthService
from utils.logger import get_logger

logger = get_logger(__name__)

router = APIRouter(prefix="/auth", tags=["Authentication"])


def get_auth_service(db: Session = Depends(get_db)) -> AuthService:
    """Dependency بترجع نسخة من AuthService مربوطة بجلسة الداتابيز الحالية."""
    return AuthService(db)


@router.post(
    "/register",
    response_model=TokenResponse,
    status_code=status.HTTP_201_CREATED,
    summary="إنشاء حساب مستخدم جديد",
)
def register(
    payload: UserRegisterRequest,
    service: AuthService = Depends(get_auth_service),
) -> TokenResponse:
    """ينشئ مستخدمًا جديدًا ويرجع JWT access token مباشرة (تسجيل دخول تلقائي)."""
    user, token = service.register(
        full_name=payload.full_name, email=payload.email, password=payload.password
    )
    return AuthService.build_token_response(user, token)


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="تسجيل الدخول",
)
def login(
    payload: UserLoginRequest,
    service: AuthService = Depends(get_auth_service),
) -> TokenResponse:
    user, token = service.login(email=payload.email, password=payload.password)
    return AuthService.build_token_response(user, token)


@router.get(
    "/me",
    response_model=UserResponse,
    summary="بيانات المستخدم الحالي",
)
def get_me(current_user: User = Depends(get_current_user)) -> UserResponse:
    """يرجع بيانات المستخدم المرتبط بالـ JWT token الحالي."""
    return UserResponse.model_validate(current_user)
