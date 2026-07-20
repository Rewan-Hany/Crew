"""
Pydantic Schemas الخاصة بإعدادات المستخدم (User Settings).
"""

import uuid
from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, ConfigDict, Field


class UserSettingsResponse(BaseModel):
    """تمثيل إعدادات المستخدم كما تُعاد للـ Frontend."""

    id: uuid.UUID
    user_id: uuid.UUID
    language: str
    theme: str
    notifications_enabled: bool
    extra_preferences: dict[str, Any]
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class UserSettingsUpdateRequest(BaseModel):
    """
    طلب تحديث إعدادات المستخدم.

    كل الحقول اختيارية — يتم تحديث القيم المُرسلة فقط (Partial Update)،
    وتبقى بقية الإعدادات كما هي.
    """

    language: Optional[str] = Field(None, min_length=2, max_length=10)
    theme: Optional[str] = Field(None, min_length=2, max_length=20)
    notifications_enabled: Optional[bool] = None
    extra_preferences: Optional[dict[str, Any]] = None
