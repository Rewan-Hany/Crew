"""
خدمة الـ Authentication (Auth Service).

تحتوي على منطق العمل الخاص بالتسجيل وتسجيل الدخول: التحقق من عدم تكرار
البريد الإلكتروني، تشفير كلمة المرور، إنشاء JWT tokens، والتحقق من بيانات
الدخول.
"""

from sqlalchemy.orm import Session

from config.settings import settings
from crud.user import UserCRUD
from crud.user_settings import UserSettingsCRUD
from models.user import User
from schemas.auth import TokenResponse, UserResponse
from utils.exceptions import InactiveUserError, InvalidCredentialsError, UserAlreadyExistsError
from utils.logger import get_logger
from utils.security import create_access_token, hash_password, verify_password

logger = get_logger(__name__)


class AuthService:
    def __init__(self, db: Session) -> None:
        self.db = db

    # ------------------------------------------------------------------
    # تسجيل مستخدم جديد
    # ------------------------------------------------------------------
    def register(self, *, full_name: str, email: str, password: str) -> tuple[User, str]:
        existing_user = UserCRUD.get_by_email(self.db, email)
        if existing_user is not None:
            raise UserAlreadyExistsError(email)

        hashed_password = hash_password(password)
        user = UserCRUD.create(
            self.db, full_name=full_name, email=email, hashed_password=hashed_password
        )

        # ننشئ صف إعدادات افتراضي لكل مستخدم جديد عشان GET /settings يشتغل فورًا
        UserSettingsCRUD.create_default(self.db, user.id)

        token = create_access_token(subject=str(user.id))
        logger.info("تم تسجيل مستخدم جديد: id=%s email=%s", user.id, user.email)
        return user, token

    # ------------------------------------------------------------------
    # تسجيل الدخول
    # ------------------------------------------------------------------
    def login(self, *, email: str, password: str) -> tuple[User, str]:
        user = UserCRUD.get_by_email(self.db, email)
        if user is None or not verify_password(password, user.hashed_password):
            raise InvalidCredentialsError()

        if not user.is_active:
            raise InactiveUserError()

        token = create_access_token(subject=str(user.id))
        logger.info("تسجيل دخول ناجح: id=%s email=%s", user.id, user.email)
        return user, token

    @staticmethod
    def build_token_response(user: User, token: str) -> TokenResponse:
        return TokenResponse(
            access_token=token,
            expires_in_minutes=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES,
            user=UserResponse.model_validate(user),
        )
