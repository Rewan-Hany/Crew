"""
خدمة سجل الأنشطة (Activity Service).

توفر واجهة موحّدة لتسجيل الأنشطة (تُستدعى من الخدمات الأخرى مثل
EmployeeService) بالإضافة إلى استعلام السجل بشكل مُصفَّح (paginated).
"""

import uuid
from typing import Any, Optional

from sqlalchemy.orm import Session

from crud.activity_log import ActivityLogCRUD
from models.activity_log import ActivityAction, ActivityLog
from utils.logger import get_logger

logger = get_logger(__name__)


class ActivityService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def log(
        self,
        *,
        action: ActivityAction,
        entity_type: str,
        description: str,
        user_id: Optional[uuid.UUID] = None,
        entity_id: Optional[str] = None,
        extra_data: Optional[dict[str, Any]] = None,
    ) -> ActivityLog:
        """يسجّل نشاطًا جديدًا في جدول activity_logs."""
        log_entry = ActivityLogCRUD.create(
            self.db,
            action=action,
            entity_type=entity_type,
            description=description,
            user_id=user_id,
            entity_id=entity_id,
            extra_data=extra_data,
        )
        logger.info(
            "Activity logged: action=%s entity_type=%s entity_id=%s",
            action.value,
            entity_type,
            entity_id,
        )
        return log_entry

    def list_activity(self, *, skip: int = 0, limit: int = 50) -> tuple[list[ActivityLog], int]:
        return ActivityLogCRUD.list_paginated(self.db, skip=skip, limit=limit)
