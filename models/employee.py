"""
نموذج قاعدة البيانات (ORM Model) الخاص بموظف الـ AI.
"""

import enum
import uuid
from datetime import datetime

from sqlalchemy import DateTime, Enum, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.sql import func

from database.session import Base


class EmployeeStatus(str, enum.Enum):
    """
    حالة الموظف:
    - pending: تم إنشاؤه بواسطة Gemini لكن لم يتم توظيفه (تفعيله) بعد.
    - hired: تم توظيفه وهو جاهز/يعمل فعليًا.
    - paused: تم إيقافه مؤقتًا.
    - archived: تم حذفه منطقيًا (soft-delete) — غير مستخدم حاليًا لكن متاح للتوسع.
    """

    PENDING = "pending"
    HIRED = "hired"
    PAUSED = "paused"
    ARCHIVED = "archived"


class Employee(Base):
    __tablename__ = "employees"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True
    )

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    department: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(255), nullable=False)
    goal: Mapped[str] = mapped_column(Text, nullable=False)

    # قوائم/كائنات JSON — بنخزنها كـ JSONB عشان مرونة الاستعلام والفهرسة في Postgres
    responsibilities: Mapped[list] = mapped_column(JSONB, nullable=False, default=list)
    daily_tasks: Mapped[list] = mapped_column(JSONB, nullable=False, default=list)
    weekly_tasks: Mapped[list] = mapped_column(JSONB, nullable=False, default=list)
    required_tools: Mapped[list] = mapped_column(JSONB, nullable=False, default=list)
    permissions: Mapped[list] = mapped_column(JSONB, nullable=False, default=list)

    # الوصف الأصلي اللي كتبه صاحب الشركة بالعربي — نحتفظ بيه للمرجعية والـ auditing
    raw_description: Mapped[str] = mapped_column(Text, nullable=True)

    status: Mapped[EmployeeStatus] = mapped_column(
        Enum(
            EmployeeStatus,
            name="employee_status",
            native_enum=True,
            values_callable=lambda enum_cls: [member.value for member in enum_cls],
        ),
        nullable=False,
        default=EmployeeStatus.PENDING,
        server_default=EmployeeStatus.PENDING.value,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
    hired_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=True)

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Employee id={self.id} name={self.name!r} status={self.status}>"
