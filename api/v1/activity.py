"""
Endpoints خاصة بسجل الأنشطة (Activity Logs).

* GET /activity — قائمة الأنشطة مُصفَّحة (paginated)، من الأحدث إلى الأقدم (محمي بـ JWT).
"""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from api.deps import get_current_user
from database.session import get_db
from models.user import User
from schemas.activity import ActivityLogListResponse, ActivityLogResponse
from services.activity_service import ActivityService

router = APIRouter(prefix="/activity", tags=["Activity Logs"])


def get_activity_service(db: Session = Depends(get_db)) -> ActivityService:
    """Dependency بترجع نسخة من ActivityService مربوطة بجلسة الداتابيز الحالية."""
    return ActivityService(db)


@router.get(
    "",
    response_model=ActivityLogListResponse,
    summary="عرض سجل الأنشطة",
)
def list_activity(
    skip: int = Query(0, ge=0, description="عدد العناصر التي يتم تخطيها (pagination)"),
    limit: int = Query(50, ge=1, le=200, description="أقصى عدد عناصر في الصفحة الواحدة"),
    service: ActivityService = Depends(get_activity_service),
    current_user: User = Depends(get_current_user),
) -> ActivityLogListResponse:
    """يرجع سجل الأنشطة مرتّبًا من الأحدث إلى الأقدم مع دعم Pagination."""
    items, total = service.list_activity(skip=skip, limit=limit)
    return ActivityLogListResponse(
        total=total,
        skip=skip,
        limit=limit,
        items=[ActivityLogResponse.model_validate(item) for item in items],
    )
