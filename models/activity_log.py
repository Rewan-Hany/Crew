"""
نموذج قاعدة البيانات (ORM Model) الخاص بسجلّ الأنشطة (Activity Logs).

يُسجَّل فيه تلقائيًا كل عملية مهمة تحدث في النظام (إنشاء موظف، توظيفه،
حذفه، تغيير حالته...) لأغراض الـ auditing وعرضها في الـ Dashboard.
"""

import enum
import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, Enum, ForeignKey, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.sql import func

from database.session import Base


class ActivityAction(str, enum.Enum):
    """أنواع العمليات التي يتم تسجيلها في سجل الأنشطة."""

    EMPLOYEE_CREATED = "employee_created"
    EMPLOYEE_HIRED = "employee_hired"
    EMPLOYEE_DELETED = "employee_deleted"
    EMPLOYEE_STATUS_CHANGED = "employee_status_changed"


class ActivityLog(Base):
    __tablename__ = "activity_logs"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True
    )

    # nullable=True عشان لو حصل تسجيل من عملية نظامية بدون مستخدم مرتبط بيها
    user_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )

    action: Mapped[ActivityAction] = mapped_column(
        Enum(
            ActivityAction,
            name="activity_action",
            native_enum=True,
            values_callable=lambda enum_cls: [member.value for member in enum_cls],
        ),
        nullable=False,
        index=True,
    )

    entity_type: Mapped[str] = mapped_column(String(100), nullable=False)
    entity_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    description: Mapped[str] = mapped_column(Text, nullable=False)

    # تفاصيل إضافية حرة الشكل (قيمة قديمة/جديدة، إلخ) لمرونة أكبر عند العرض
    extra_data: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
        index=True,
    )

    def __repr__(self) -> str:  # pragma: no cover
        return f"<ActivityLog id={self.id} action={self.action}>"
