"""
Application configuration.

يقرأ كل الإعدادات من متغيرات البيئة (.env) باستخدام pydantic-settings.
هذا هو المصدر الوحيد للحقيقة (Single Source of Truth) لأي إعداد في المشروع.
"""

from functools import lru_cache
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # ---- App ----
    APP_NAME: str = "Crew Backend"
    APP_ENV: str = "development"
    APP_DEBUG: bool = True
    API_V1_PREFIX: str = "/api/v1"

    # ---- CORS ----
    CORS_ORIGINS: List[str] = ["*"]

    # ---- Database ----
    # لا يوجد قيمة افتراضية هنا عمدًا — القيمة الصحيحة يجب أن تأتي دائمًا من
    # ملف .env (وليس .env.example). لو الملف مش موجود أو المتغير مش متعرّف،
    # pydantic-settings هيرمي خطأ عند الإقلاع بدل ما يشتغل بقيمة خاطئة بصمت.
    DATABASE_URL: str

    # ---- JWT Authentication ----
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24 ساعة افتراضيًا

    # ---- Gemini ----
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-1.5-pro"

    # ---- Logging ----
    LOG_LEVEL: str = "INFO"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    """
    يرجع نسخة واحدة مشتركة (cached) من الإعدادات، بدل ما يقرأ .env في كل مرة.
    """
    return Settings()


settings = get_settings()
