"""
نموذج قاعدة البيانات (ORM Model) الخاص بإعدادات المستخدم (User Settings).

كل مستخدم له صف واحد فقط من الإعدادات (علاقة One-to-One مع Users)
يستطيع من خلاله حفظ تفضيلاته الخاصة داخل النظام.
"""

import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, String
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.sql import func

from database.session import Base


class UserSettings(Base):
    __tablename__ = "user_settings"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
        index=True,
    )

    # ---- تفضيلات عامة قابلة للتوسع ----
    language: Mapped[str] = mapped_column(String(10), nullable=False, default="ar")
    theme: Mapped[str] = mapped_column(String(20), nullable=False, default="light")
    notifications_enabled: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True
    )

    # أي إعدادات إضافية حرة الشكل يحتاجها الفرونت إند مستقبلًا بدون تعديل
    # الـ schema في قاعدة البيانات
    extra_preferences: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    def __repr__(self) -> str:  # pragma: no cover
        return f"<UserSettings id={self.id} user_id={self.user_id}>"
