"""
Endpoints خاصة بالموظفين (Employees).

هذه الطبقة (API layer) لا تحتوي على أي منطق عمل — فقط:
1. استقبال الطلب والتحقق من صحته عبر Pydantic (تلقائيًا من FastAPI).
2. استدعاء EmployeeService المناسب.
3. إرجاع رد منسّق للـ Frontend.
"""

import uuid

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from api.deps import get_current_user
from database.session import get_db
from models.user import User
from schemas.employee import (
    EmployeeCreateRequest,
    EmployeeHireRequest,
    EmployeeListResponse,
    EmployeeResponse,
    EmployeeStatusUpdateRequest,
)
from services.employee_service import EmployeeService
from utils.logger import get_logger

logger = get_logger(__name__)

router = APIRouter(prefix="/employees", tags=["Employees"])


def get_employee_service(db: Session = Depends(get_db)) -> EmployeeService:
    """Dependency بترجع نسخة من EmployeeService مربوطة بجلسة الداتابيز الحالية."""
    return EmployeeService(db)


@router.post(
    "/create",
    response_model=EmployeeResponse,
    status_code=status.HTTP_201_CREATED,
    summary="إنشاء موظف AI جديد من وصف طبيعي بالعربي",
)
def create_employee(
    payload: EmployeeCreateRequest,
    service: EmployeeService = Depends(get_employee_service),
    current_user: User = Depends(get_current_user),
) -> EmployeeResponse:
    """
    يستقبل وصف الموظف بالعربي، يرسله لـ Gemini لتحويله لمواصفات منظمة،
    ثم يحفظ الموظف في قاعدة البيانات بحالة `pending` (لم يتم توظيفه بعد).
    """
    employee = service.create_employee_from_description(
        payload.description, actor_user_id=current_user.id
    )
    return EmployeeResponse.model_validate(employee)


@router.post(
    "/hire",
    response_model=EmployeeResponse,
    summary="توظيف (تفعيل) موظف موجود مسبقًا",
)
def hire_employee(
    payload: EmployeeHireRequest,
    service: EmployeeService = Depends(get_employee_service),
    current_user: User = Depends(get_current_user),
) -> EmployeeResponse:
    """
    يفعّل الموظف عبر بناء وتشغيل الـ LangGraph agent الخاص به، ويغيّر حالته
    إلى `hired`.
    """
    employee = service.hire_employee(payload.employee_id, actor_user_id=current_user.id)
    return EmployeeResponse.model_validate(employee)


@router.get(
    "",
    response_model=EmployeeListResponse,
    summary="عرض كل الموظفين",
)
def list_employees(
    skip: int = Query(0, ge=0, description="عدد العناصر التي يتم تخطيها (pagination)"),
    limit: int = Query(50, ge=1, le=200, description="أقصى عدد عناصر في الصفحة الواحدة"),
    service: EmployeeService = Depends(get_employee_service),
    current_user: User = Depends(get_current_user),
) -> EmployeeListResponse:
    items, total = service.list_employees(skip=skip, limit=limit)
    return EmployeeListResponse(
        total=total,
        items=[EmployeeResponse.model_validate(item) for item in items],
    )


@router.get(
    "/{employee_id}",
    response_model=EmployeeResponse,
    summary="عرض تفاصيل موظف معين",
)
def get_employee(
    employee_id: uuid.UUID,
    service: EmployeeService = Depends(get_employee_service),
    current_user: User = Depends(get_current_user),
) -> EmployeeResponse:
    employee = service.get_employee_or_404(employee_id)
    return EmployeeResponse.model_validate(employee)


@router.patch(
    "/{employee_id}/status",
    response_model=EmployeeResponse,
    summary="تحديث حالة موظف",
)
def update_employee_status(
    employee_id: uuid.UUID,
    payload: EmployeeStatusUpdateRequest,
    service: EmployeeService = Depends(get_employee_service),
    current_user: User = Depends(get_current_user),
) -> EmployeeResponse:
    """
    يحدّث حالة الموظف إلى إحدى القيم المسموح بها فقط:
    `pending` / `hired` / `paused` / `archived`.
    """
    employee = service.update_status(
        employee_id, payload.status, actor_user_id=current_user.id
    )
    return EmployeeResponse.model_validate(employee)


@router.delete(
    "/{employee_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="حذف موظف",
)
def delete_employee(
    employee_id: uuid.UUID,
    service: EmployeeService = Depends(get_employee_service),
    current_user: User = Depends(get_current_user),
) -> None:
    service.delete_employee(employee_id, actor_user_id=current_user.id)
    return None
