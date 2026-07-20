"""
خدمة إحصائيات لوحة التحكم (Stats Service).

تجمع بيانات من عدة استعلامات تجميعية على جدول employees وتبنيها في شكل
موحّد يستخدمه GET /api/v1/stats/dashboard.
"""

from sqlalchemy.orm import Session

from crud.employee import EmployeeStatsCRUD
from schemas.employee import EmployeeResponse
from schemas.stats import DashboardStatsResponse
from utils.logger import get_logger

logger = get_logger(__name__)


class StatsService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_dashboard_stats(self) -> DashboardStatsResponse:
        total_employees = EmployeeStatsCRUD.count_all(self.db)
        employees_by_status = EmployeeStatsCRUD.count_by_status(self.db)
        total_tasks = EmployeeStatsCRUD.sum_total_tasks(self.db)

        recently_created = EmployeeStatsCRUD.get_recently_created(self.db, limit=5)
        recently_hired = EmployeeStatsCRUD.get_recently_hired(self.db, limit=5)

        logger.info(
            "تم بناء إحصائيات الـ Dashboard: total_employees=%s total_tasks=%s",
            total_employees,
            total_tasks,
        )

        return DashboardStatsResponse(
            total_employees=total_employees,
            employees_by_status=employees_by_status,
            total_tasks=total_tasks,
            recently_created_employees=[
                EmployeeResponse.model_validate(item) for item in recently_created
            ],
            recently_hired_employees=[
                EmployeeResponse.model_validate(item) for item in recently_hired
            ],
        )
