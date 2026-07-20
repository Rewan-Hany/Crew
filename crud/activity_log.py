"""
طبقة CRUD الخاصة بسجل الأنشطة (Activity Logs).
"""

import uuid
from typing import Any, Optional

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from models.activity_log import ActivityAction, ActivityLog


class ActivityLogCRUD:
    """استعلامات قاعدة البيانات المباشرة الخاصة بجدول activity_logs."""

    @staticmethod
    def create(
        db: Session,
        *,
        action: ActivityAction,
        entity_type: str,
        description: str,
        user_id: Optional[uuid.UUID] = None,
        entity_id: Optional[str] = None,
        extra_data: Optional[dict[str, Any]] = None,
    ) -> ActivityLog:
        log_entry = ActivityLog(
            id=uuid.uuid4(),
            user_id=user_id,
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            description=description,
            extra_data=extra_data or {},
        )
        db.add(log_entry)
        db.commit()
        db.refresh(log_entry)
        return log_entry

    @staticmethod
    def list_paginated(
        db: Session, *, skip: int = 0, limit: int = 50
    ) -> tuple[list[ActivityLog], int]:
        items_stmt = (
            select(ActivityLog)
            .order_by(ActivityLog.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        items = list(db.scalars(items_stmt).all())

        total = db.scalar(select(func.count()).select_from(ActivityLog)) or 0
        return items, total
