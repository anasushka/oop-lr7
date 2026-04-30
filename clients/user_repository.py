from typing import Optional

from sqlalchemy.orm import Session

from clients.orm import UserDB
from controllers.interfaces import AbstractUserRepository


class UserRepository(AbstractUserRepository):
    def __init__(self, db: Session) -> None:
        self._db = db

    def get_by_id(self, user_id: int) -> Optional[UserDB]:
        return self._db.query(UserDB).filter(UserDB.id == user_id).first()

    def get_by_email(self, email: str) -> Optional[UserDB]:
        return self._db.query(UserDB).filter(UserDB.email == email).first()

    def create(self, email: str, hashed_password: str, full_name: str, is_admin: bool = False) -> UserDB:
        user = UserDB(email=email, hashed_password=hashed_password, full_name=full_name, is_admin=is_admin)
        self._db.add(user)
        self._db.commit()
        self._db.refresh(user)
        return user
