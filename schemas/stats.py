"""
Pydantic Schemas الخاصة بإحصائيات لوحة التحكم (Dashboard Stats).
"""

from typing import Dict, List

from pydantic import BaseModel

from schemas.employee import EmployeeResponse


class DashboardStatsResponse(BaseModel):
    """رد API الخاص بإحصائيات لوحة التحكم الرئيسية."""

    total_employees: int
    employees_by_status: Dict[str, int]
    total_tasks: int
    recently_created_employees: List[EmployeeResponse]
    recently_hired_employees: List[EmployeeResponse]
