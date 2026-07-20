"""
Pydantic Schemas الخاصة بالـ Authentication (تسجيل، دخول، توكن، مستخدم).
"""

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


# ---------------------------------------------------------------------------
# طلبات (Requests)
# ---------------------------------------------------------------------------
class UserRegisterRequest(BaseModel):
    """طلب إنشاء حساب مستخدم جديد."""

    full_name: str = Field(..., min_length=2, max_length=255, description="الاسم الكامل")
    email: EmailStr = Field(..., description="البريد الإلكتروني")
    password: str = Field(..., min_length=8, max_length=128, description="كلمة المرور")

    @field_validator("full_name")
    @classmethod
    def full_name_must_not_be_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("الاسم لا يمكن أن يكون فارغًا")
        return value.strip()


class UserLoginRequest(BaseModel):
    """طلب تسجيل الدخول."""

    email: EmailStr = Field(..., description="البريد الإلكتروني")
    password: str = Field(..., min_length=1, description="كلمة المرور")


# ---------------------------------------------------------------------------
# ردود (Responses)
# ---------------------------------------------------------------------------
class UserResponse(BaseModel):
    """تمثيل المستخدم كما يُعاد للـ Frontend (بدون كلمة المرور طبعًا)."""

    id: uuid.UUID
    full_name: str
    email: EmailStr
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TokenResponse(BaseModel):
    """رد الـ API عند نجاح تسجيل الدخول أو التسجيل."""

    access_token: str
    token_type: str = "bearer"
    expires_in_minutes: int
    user: UserResponse
