"""
نقطة الدخول الرئيسية لتطبيق Crew Backend.

تشغيل التطبيق محليًا:
    uvicorn main:app --reload --host 0.0.0.0 --port 8000

بعد التشغيل:
    - Swagger UI: http://localhost:8000/docs
    - ReDoc:      http://localhost:8000/redoc
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.v1 import api_v1_router
from config.settings import settings
from database.session import Base, engine
from utils.error_handlers import register_error_handlers
from utils.logger import get_logger

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    يُنفَّذ عند بدء تشغيل التطبيق وعند إيقافه.

    ملاحظة: create_all() هنا مناسب للتطوير السريع في مرحلة الـ MVP.
    في الإنتاج يُفضّل استخدام Alembic migrations بدلاً من الاعتماد
    على create_all().
    """
    logger.info("بدء تشغيل %s في بيئة: %s", settings.APP_NAME, settings.APP_ENV)

    from models import (  # noqa: F401  — لازم يتم استيراد كل الموديلز قبل create_all
        activity_log,
        employee,
        user,
        user_settings,
    )

    Base.metadata.create_all(bind=engine)
    logger.info("تم التأكد من وجود جداول قاعدة البيانات.")

    yield

    logger.info("جارِ إيقاف تشغيل %s...", settings.APP_NAME)


app = FastAPI(
    title=settings.APP_NAME,
    description="Backend API لمنصة Crew — منصة توظيف وإدارة موظفي الذكاء الاصطناعي.",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

register_error_handlers(app)

app.include_router(api_v1_router, prefix=settings.API_V1_PREFIX)


@app.get("/", tags=["Health"])
def root() -> dict:
    """Health check أساسي."""
    return {"success": True, "message": f"{settings.APP_NAME} is running."}


@app.get("/health", tags=["Health"])
def health_check() -> dict:
    """Health check مخصص لأدوات المراقبة (uptime monitors, load balancers)."""
    return {"status": "ok"}
