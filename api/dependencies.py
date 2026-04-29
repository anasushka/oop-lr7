from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from clients.database import get_session
from clients.user_repository import UserRepository
from models.user import UserDB
from shared.errors import ForbiddenError, UnauthorizedError
from shared.security import decode_token

bearer_scheme = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Session = Depends(get_session),
) -> UserDB:
    payload = decode_token(credentials.credentials)
    user_id = payload.get("sub")
    if not user_id:
        raise UnauthorizedError()
    user = UserRepository(db).get_by_id(int(user_id))
    if not user:
        raise UnauthorizedError()
    return user


def get_admin_user(current_user: UserDB = Depends(get_current_user)) -> UserDB:
    if not current_user.is_admin:
        raise ForbiddenError()
    return current_user
