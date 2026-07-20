"""
أدوات الأمان (Security Utilities):
- تشفير/التحقق من كلمات المرور باستخدام bcrypt مباشرة.
- إنشاء وفك تشفير JWT Access Tokens.

هذه الطبقة مستقلة عن FastAPI عمدًا (زي utils/exceptions.py) — أي استثناء
يحدث هنا هو CrewException مخصص، ويُترجَم لاحقًا في الـ dependency/API layer.
"""

from datetime import datetime, timedelta, timezone
from typing import Any

import bcrypt
from jose import JWTError, jwt

from config.settings import settings
from utils.exceptions import InvalidTokenError

_TOKEN_TYPE = "access"

# bcrypt يتجاهل أي بايت بعد الـ 72 بايت الأولى من كلمة المرور — نقطعها يدويًا
# بدل ما نسيب المكتبة ترمي خطأ أو تتصرف بشكل غير متوقع مع كلمات مرور طويلة
# جدًا أو تحتوي على رموز يونيكود متعددة البايت.
_MAX_PASSWORD_BYTES = 72


def _truncate_password(plain_password: str) -> bytes:
    return plain_password.encode("utf-8")[:_MAX_PASSWORD_BYTES]


def hash_password(plain_password: str) -> str:
    """يشفّر كلمة مرور نصية باستخدام bcrypt."""
    hashed = bcrypt.hashpw(_truncate_password(plain_password), bcrypt.gensalt())
    return hashed.decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """يتحقق أن كلمة المرور النصية تطابق النسخة المشفّرة."""
    try:
        return bcrypt.checkpw(
            _truncate_password(plain_password), hashed_password.encode("utf-8")
        )
    except ValueError:
        # هاش غير صالح/تالف — يُعامَل كعدم تطابق بدل ما يُسقِط الطلب بخطأ 500
        return False


def create_access_token(subject: str, extra_claims: dict[str, Any] | None = None) -> str:
    """
    ينشئ JWT Access Token موقّع.

    subject: عادة هو معرف المستخدم (user.id) كنص.
    """
    now = datetime.now(timezone.utc)
    expire = now + timedelta(minutes=settings.JWT_ACCESS_TOKEN_EXPIRE_MINUTES)

    payload: dict[str, Any] = {
        "sub": subject,
        "type": _TOKEN_TYPE,
        "iat": now,
        "exp": expire,
    }
    if extra_claims:
        payload.update(extra_claims)

    return jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)


def decode_access_token(token: str) -> dict[str, Any]:
    """
    يفك تشفير الـ JWT ويتحقق من صلاحيته وتوقيعه.

    يرمي InvalidTokenError لو التوكن غير صالح، منتهي الصلاحية، أو موقّع بمفتاح خاطئ.
    """
    try:
        payload = jwt.decode(
            token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM]
        )
    except JWTError as exc:
        raise InvalidTokenError(str(exc)) from exc

    if payload.get("type") != _TOKEN_TYPE:
        raise InvalidTokenError("نوع التوكن غير صحيح")

    return payload
