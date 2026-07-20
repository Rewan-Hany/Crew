"""
Pydantic Schemas الخاصة بسجل الأنشطة (Activity Logs).
"""

import uuid
from datetime import datetime
from typing import Any, List, Optional

from pydantic import BaseModel, ConfigDict

from models.activity_log import ActivityAction


class ActivityLogResponse(BaseModel):
    """تمثيل سجل نشاط واحد كما يُعاد للـ Frontend."""

    id: uuid.UUID
    user_id: Optional[uuid.UUID] = None
    action: ActivityAction
    entity_type: str
    entity_id: Optional[str] = None
    description: str
    extra_data: dict[str, Any]
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ActivityLogListResponse(BaseModel):
    """رد مُصفَّح (paginated) لقائمة سجلات الأنشطة، من الأحدث إلى الأقدم."""

    total: int
    skip: int
    limit: int
    items: List[ActivityLogResponse]
