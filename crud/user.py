"""
طبقة CRUD الخاصة بالمستخدمين (Users).
"""

import uuid
from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from models.user import User


class UserCRUD:
    """استعلامات قاعدة البيانات المباشرة الخاصة بجدول users."""

    @staticmethod
    def get_by_id(db: Session, user_id: uuid.UUID) -> Optional[User]:
        return db.get(User, user_id)

    @staticmethod
    def get_by_email(db: Session, email: str) -> Optional[User]:
        stmt = select(User).where(User.email == email.lower())
        return db.scalars(stmt).first()

    @staticmethod
    def create(db: Session, *, full_name: str, email: str, hashed_password: str) -> User:
        user = User(
            id=uuid.uuid4(),
            full_name=full_name,
            email=email.lower(),
            hashed_password=hashed_password,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        return user
