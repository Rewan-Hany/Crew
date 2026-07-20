"""
طبقة CRUD للاستعلامات التجميعية (Aggregate) الخاصة بالموظفين، مستخدمة فقط
من services/stats_service.py لبناء إحصائيات لوحة التحكم.

هذه الاستعلامات للقراءة فقط (Read-only) ولا تؤثر على services/employee_service.py
الموجود مسبقًا، حفاظًا على استقرار الكود العامل بالفعل.
"""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from models.employee import Employee, EmployeeStatus


class EmployeeStatsCRUD:
    """استعلامات تجميعية للقراءة فقط على جدول employees."""

    @staticmethod
    def count_all(db: Session) -> int:
        return db.scalar(select(func.count()).select_from(Employee)) or 0

    @staticmethod
    def count_by_status(db: Session) -> dict[str, int]:
        stmt = select(Employee.status, func.count()).group_by(Employee.status)
        rows = db.execute(stmt).all()

        # نبدأ بكل الحالات المعروفة بصفر، عشان الفرونت إند ياخد شكل ثابت دايمًا
        counts: dict[str, int] = {status.value: 0 for status in EmployeeStatus}
        for status, count in rows:
            status_value = status.value if isinstance(status, EmployeeStatus) else status
            counts[status_value] = count
        return counts

    @staticmethod
    def sum_total_tasks(db: Session) -> int:
        """
        إجمالي المهام لكل الموظفين = مجموع عدد عناصر daily_tasks و weekly_tasks
        في كل الصفوف (jsonb_array_length لكل عمود).
        """
        daily_len = func.coalesce(func.jsonb_array_length(Employee.daily_tasks), 0)
        weekly_len = func.coalesce(func.jsonb_array_length(Employee.weekly_tasks), 0)

        stmt = select(func.coalesce(func.sum(daily_len + weekly_len), 0))
        return int(db.scalar(stmt) or 0)

    @staticmethod
    def get_recently_created(db: Session, limit: int = 5) -> list[Employee]:
        stmt = select(Employee).order_by(Employee.created_at.desc()).limit(limit)
        return list(db.scalars(stmt).all())

    @staticmethod
    def get_recently_hired(db: Session, limit: int = 5) -> list[Employee]:
        stmt = (
            select(Employee)
            .where(Employee.hired_at.is_not(None))
            .order_by(Employee.hired_at.desc())
            .limit(limit)
        )
        return list(db.scalars(stmt).all())
