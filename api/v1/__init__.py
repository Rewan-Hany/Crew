from fastapi import APIRouter

from api.v1.activity import router as activity_router
from api.v1.auth import router as auth_router
from api.v1.employees import router as employees_router
from api.v1.settings import router as settings_router
from api.v1.stats import router as stats_router

api_v1_router = APIRouter()
api_v1_router.include_router(auth_router)
api_v1_router.include_router(employees_router)
api_v1_router.include_router(stats_router)
api_v1_router.include_router(activity_router)
api_v1_router.include_router(settings_router)

__all__ = ["api_v1_router"]
