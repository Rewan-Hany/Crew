"""
إعداد الاتصال بقاعدة البيانات (PostgreSQL) عن طريق SQLAlchemy.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from config.settings import settings

engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,  # يتأكد إن الاتصال حي قبل ما يستخدمه (يمنع أخطاء "connection closed")
    future=True,
)

SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False,
    future=True,
)


class Base(DeclarativeBase):
    """الكلاس الأساسي لكل الـ Models في المشروع."""

    pass


def get_db():
    """
    Dependency بتستخدم في FastAPI عشان تفتح جلسة داتابيز لكل request
    وتقفلها تلقائيًا بعد ما ينتهي (حتى لو حصل خطأ).
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
