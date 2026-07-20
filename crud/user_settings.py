"""
طبقة CRUD الخاصة بإعدادات المستخدم (User Settings).
"""

import uuid
from typing import Any, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from models.user_settings import UserSettings


class UserSettingsCRUD:
    """استعلامات قاعدة البيانات المباشرة الخاصة بجدول user_settings."""

    @staticmethod
    def get_by_user_id(db: Session, user_id: uuid.UUID) -> Optional[UserSettings]:
        stmt = select(UserSettings).where(UserSettings.user_id == user_id)
        return db.scalars(stmt).first()

    @staticmethod
    def create_default(db: Session, user_id: uuid.UUID) -> UserSettings:
        settings_row = UserSettings(id=uuid.uuid4(), user_id=user_id)
        db.add(settings_row)
        db.commit()
        db.refresh(settings_row)
        return settings_row

    @staticmethod
    def update(db: Session, settings_row: UserSettings, values: dict[str, Any]) -> UserSettings:
        for field, value in values.items():
            setattr(settings_row, field, value)
        db.commit()
        db.refresh(settings_row)
        return settings_row
