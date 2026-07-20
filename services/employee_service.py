"""
خدمة الموظفين (Employee Service).

هذه الطبقة تحتوي على منطق العمل (Business Logic) الفعلي:
- تنسيق العملية الكاملة لإنشاء موظف (استدعاء Gemini ثم الحفظ في قاعدة البيانات).
- عمليات CRUD الأساسية.
- تنسيق عملية "التوظيف" (hire) التي تُفعّل الموظف عبر LangGraph.

الـ API layer (api/v1/employees.py) لا يجب أن تحتوي على أي منطق عمل — فقط
تستقبل الطلب، تستدعي الخدمة المناسبة، وتُرجع الرد.
"""

import uuid
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from agents.langgraph_service import get_langgraph_service
from models.activity_log import ActivityAction
from models.employee import Employee, EmployeeStatus
from schemas.employee import EmployeeSpec
from services.activity_service import ActivityService
from services.gemini_service import get_gemini_service
from utils.exceptions import (
    EmployeeAlreadyHiredError,
    EmployeeNotFoundError,
    InvalidEmployeeStatusError,
)
from utils.logger import get_logger

logger = get_logger(__name__)


class EmployeeService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.gemini_service = get_gemini_service()
        self.langgraph_service = get_langgraph_service()
        self.activity_service = ActivityService(db)

    # ------------------------------------------------------------------
    # إنشاء موظف من وصف طبيعي بالعربي
    # ------------------------------------------------------------------
    def create_employee_from_description(
        self, description: str, actor_user_id: Optional[uuid.UUID] = None
    ) -> Employee:
        spec: EmployeeSpec = self.gemini_service.generate_employee_spec(description)
        employee = self._persist_employee(spec, raw_description=description)

        self.activity_service.log(
            action=ActivityAction.EMPLOYEE_CREATED,
            entity_type="employee",
            entity_id=str(employee.id),
            description=f"تم إنشاء الموظف '{employee.name}' ({employee.role})",
            user_id=actor_user_id,
        )
        return employee

    def _persist_employee(self, spec: EmployeeSpec, raw_description: str) -> Employee:
        employee = Employee(
            id=uuid.uuid4(),
            name=spec.name,
            department=spec.department,
            role=spec.role,
            goal=spec.goal,
            responsibilities=spec.responsibilities,
            daily_tasks=spec.daily_tasks,
            weekly_tasks=spec.weekly_tasks,
            required_tools=spec.required_tools,
            permissions=spec.permissions,
            raw_description=raw_description,
            status=EmployeeStatus.PENDING,
        )

        self.db.add(employee)
        self.db.commit()
        self.db.refresh(employee)

        logger.info("تم حفظ الموظف الجديد في قاعدة البيانات: id=%s", employee.id)
        return employee

    # ------------------------------------------------------------------
    # توظيف (تفعيل) موظف موجود
    # ------------------------------------------------------------------
    def hire_employee(
        self, employee_id: uuid.UUID, actor_user_id: Optional[uuid.UUID] = None
    ) -> Employee:
        employee = self.get_employee_or_404(employee_id)

        if employee.status == EmployeeStatus.HIRED:
            raise EmployeeAlreadyHiredError(str(employee_id))

        # إنشاء وتشغيل الـ Agent الخاص بهذا الموظف (نسخة أولية عبر LangGraph)
        self.langgraph_service.create_agent(employee)
        self.langgraph_service.hire_agent(employee)

        employee.status = EmployeeStatus.HIRED
        employee.hired_at = datetime.now(timezone.utc)

        self.db.commit()
        self.db.refresh(employee)

        self.activity_service.log(
            action=ActivityAction.EMPLOYEE_HIRED,
            entity_type="employee",
            entity_id=str(employee.id),
            description=f"تم توظيف الموظف '{employee.name}' ({employee.role})",
            user_id=actor_user_id,
        )

        logger.info("تم توظيف الموظف: id=%s name=%s", employee.id, employee.name)
        return employee

    # ------------------------------------------------------------------
    # قراءة (Read)
    # ------------------------------------------------------------------
    def list_employees(self, skip: int = 0, limit: int = 50) -> tuple[list[Employee], int]:
        items_stmt = (
            select(Employee)
            .order_by(Employee.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        items = list(self.db.scalars(items_stmt).all())

        # العدد الكلي (بدون offset/limit) — مطلوب لعرض pagination في الفرونت إند
        total_count = self.db.query(Employee).count()

        return items, total_count

    def get_employee_or_404(self, employee_id: uuid.UUID) -> Employee:
        employee = self.db.get(Employee, employee_id)
        if employee is None:
            raise EmployeeNotFoundError(str(employee_id))
        return employee

    # ------------------------------------------------------------------
    # تحديث حالة الموظف (Status Management)
    # ------------------------------------------------------------------
    def update_status(
        self,
        employee_id: uuid.UUID,
        new_status: EmployeeStatus,
        actor_user_id: Optional[uuid.UUID] = None,
    ) -> Employee:
        employee = self.get_employee_or_404(employee_id)

        if not isinstance(new_status, EmployeeStatus):
            try:
                new_status = EmployeeStatus(new_status)
            except ValueError as exc:
                raise InvalidEmployeeStatusError(
                    invalid_value=str(new_status),
                    allowed_values=[status.value for status in EmployeeStatus],
                ) from exc

        old_status = employee.status
        employee.status = new_status

        # نحدّث hired_at تلقائيًا لو الحالة الجديدة hired ولم يكن للموظف تاريخ توظيف من قبل
        if new_status == EmployeeStatus.HIRED and employee.hired_at is None:
            employee.hired_at = datetime.now(timezone.utc)

        self.db.commit()
        self.db.refresh(employee)

        self.activity_service.log(
            action=ActivityAction.EMPLOYEE_STATUS_CHANGED,
            entity_type="employee",
            entity_id=str(employee.id),
            description=(
                f"تم تغيير حالة الموظف '{employee.name}' من "
                f"'{old_status.value}' إلى '{new_status.value}'"
            ),
            user_id=actor_user_id,
            extra_data={"old_status": old_status.value, "new_status": new_status.value},
        )

        logger.info(
            "تم تحديث حالة الموظف: id=%s %s -> %s", employee.id, old_status.value, new_status.value
        )
        return employee

    # ------------------------------------------------------------------
    # حذف (Delete)
    # ------------------------------------------------------------------
    def delete_employee(
        self, employee_id: uuid.UUID, actor_user_id: Optional[uuid.UUID] = None
    ) -> None:
        employee = self.get_employee_or_404(employee_id)
        employee_name = employee.name
        employee_role = employee.role

        self.db.delete(employee)
        self.db.commit()

        self.activity_service.log(
            action=ActivityAction.EMPLOYEE_DELETED,
            entity_type="employee",
            entity_id=str(employee_id),
            description=f"تم حذف الموظف '{employee_name}' ({employee_role})",
            user_id=actor_user_id,
        )

        logger.info("تم حذف الموظف: id=%s", employee_id)
