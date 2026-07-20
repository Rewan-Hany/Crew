"""
Dependencies مشتركة بين كل الـ routers، وأهمها الـ Authentication Dependency
اللي بتستخدمها أي API محمية عشان تتأكد إن فيه مستخدم مسجّل دخول عبر JWT.
"""

import uuid

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from crud.user import UserCRUD
from database.session import get_db
from models.user import User
from utils.exceptions import InactiveUserError, InvalidTokenError
from utils.security import decode_access_token

# auto_error=True يخلي FastAPI يرجع 403 تلقائيًا لو الهيدر Authorization غير موجود
_bearer_scheme = HTTPBearer(auto_error=True)


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(_bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    """
    Dependency بتستخدم لحماية أي endpoint يتطلب تسجيل دخول.

    بتقرأ الـ Bearer token من هيدر Authorization، تتحقق من صحته، وترجع
    المستخدم المرتبط بيه. لو التوكن غير صالح أو المستخدم غير موجود/غير
    مُفعَّل، بترمي CrewException مناسب يترجم تلقائيًا لرد HTTP صحيح.
    """
    token = credentials.credentials
    payload = decode_access_token(token)

    user_id_raw = payload.get("sub")
    if not user_id_raw:
        raise InvalidTokenError()

    try:
        user_id = uuid.UUID(user_id_raw)
    except (ValueError, TypeError) as exc:
        raise InvalidTokenError() from exc

    user = UserCRUD.get_by_id(db, user_id)
    if user is None:
        raise InvalidTokenError("المستخدم المرتبط بهذا التوكن لم يعد موجودًا.")

    if not user.is_active:
        raise InactiveUserError()

    return user
