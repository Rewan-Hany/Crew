"""
خدمة إعدادات المستخدم (User Settings Service).
"""

import uuid

from sqlalchemy.orm import Session

from crud.user_settings import UserSettingsCRUD
from models.user_settings import UserSettings
from utils.logger import get_logger

logger = get_logger(__name__)


class SettingsService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_or_create_settings(self, user_id: uuid.UUID) -> UserSettings:
        """
        يرجع إعدادات المستخدم، وينشئ صف إعدادات افتراضي لو لسه مش موجود
        (مثلًا لمستخدمين تم إنشاؤهم قبل إضافة هذه الميزة).
        """
        settings_row = UserSettingsCRUD.get_by_user_id(self.db, user_id)
        if settings_row is None:
            settings_row = UserSettingsCRUD.create_default(self.db, user_id)
            logger.info("تم إنشاء إعدادات افتراضية للمستخدم: user_id=%s", user_id)
        return settings_row

    def update_settings(self, user_id: uuid.UUID, values: dict) -> UserSettings:
        settings_row = self.get_or_create_settings(user_id)

        # نحدّث فقط الحقول المُرسلة فعليًا (partial update)
        update_values = {key: value for key, value in values.items() if value is not None}

        settings_row = UserSettingsCRUD.update(self.db, settings_row, update_values)
        logger.info("تم تحديث إعدادات المستخدم: user_id=%s", user_id)
        return settings_row
