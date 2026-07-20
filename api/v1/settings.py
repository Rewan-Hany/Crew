"""
Endpoints خاصة بإعدادات المستخدم (User Settings).

* GET /settings — جلب إعدادات المستخدم الحالي (محمي بـ JWT).
* PUT /settings — تحديث إعدادات المستخدم الحالي (محمي بـ JWT).
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from api.deps import get_current_user
from database.session import get_db
from models.user import User
from schemas.settings import UserSettingsResponse, UserSettingsUpdateRequest
from services.settings_service import SettingsService

router = APIRouter(prefix="/settings", tags=["User Settings"])


def get_settings_service(db: Session = Depends(get_db)) -> SettingsService:
    """Dependency بترجع نسخة من SettingsService مربوطة بجلسة الداتابيز الحالية."""
    return SettingsService(db)


@router.get(
    "",
    response_model=UserSettingsResponse,
    summary="جلب إعدادات المستخدم الحالي",
)
def get_settings(
    service: SettingsService = Depends(get_settings_service),
    current_user: User = Depends(get_current_user),
) -> UserSettingsResponse:
    settings_row = service.get_or_create_settings(current_user.id)
    return UserSettingsResponse.model_validate(settings_row)


@router.put(
    "",
    response_model=UserSettingsResponse,
    summary="تحديث إعدادات المستخدم الحالي",
)
def update_settings(
    payload: UserSettingsUpdateRequest,
    service: SettingsService = Depends(get_settings_service),
    current_user: User = Depends(get_current_user),
) -> UserSettingsResponse:
    settings_row = service.update_settings(
        current_user.id, payload.model_dump(exclude_unset=True)
    )
    return UserSettingsResponse.model_validate(settings_row)
