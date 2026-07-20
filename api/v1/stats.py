"""
Endpoints خاصة بإحصائيات لوحة التحكم (Dashboard Stats).

* GET /stats/dashboard — إحصائيات مجمّعة عن الموظفين والمهام (محمي بـ JWT).
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from api.deps import get_current_user
from database.session import get_db
from models.user import User
from schemas.stats import DashboardStatsResponse
from services.stats_service import StatsService

router = APIRouter(prefix="/stats", tags=["Dashboard Stats"])


def get_stats_service(db: Session = Depends(get_db)) -> StatsService:
    """Dependency بترجع نسخة من StatsService مربوطة بجلسة الداتابيز الحالية."""
    return StatsService(db)


@router.get(
    "/dashboard",
    response_model=DashboardStatsResponse,
    summary="إحصائيات لوحة التحكم الرئيسية",
)
def get_dashboard_stats(
    service: StatsService = Depends(get_stats_service),
    current_user: User = Depends(get_current_user),
) -> DashboardStatsResponse:
    """
    يرجع:
    - عدد موظفي الذكاء الاصطناعي (الإجمالي وحسب الحالة).
    - إجمالي المهام (اليومية + الأسبوعية) لكل الموظفين.
    - آخر الموظفين الذين تم إنشاؤهم وآخر من تم توظيفهم.
    """
    return service.get_dashboard_stats()
