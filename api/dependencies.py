from typing import Optional

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from clients.booking_repository import BookingRepository
from clients.database import get_session
from clients.user_repository import UserRepository
from clients.zone_repository import ZoneRepository
from controllers.auth_controller import AuthController
from controllers.interfaces import AbstractBookingRepository, AbstractUserRepository, AbstractZoneRepository
from models.user import UserOut
from shared.errors import ForbiddenError, UnauthorizedError
from shared.security import decode_token

bearer_scheme = HTTPBearer(auto_error=False)


def get_user_repo(db: Session = Depends(get_session)) -> AbstractUserRepository:
    return UserRepository(db)


def get_zone_repo(db: Session = Depends(get_session)) -> AbstractZoneRepository:
    return ZoneRepository(db)


def get_booking_repo(db: Session = Depends(get_session)) -> AbstractBookingRepository:
    return BookingRepository(db)


def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme),
    user_repo: AbstractUserRepository = Depends(get_user_repo),
) -> UserOut:
    if not credentials:
        raise UnauthorizedError()
    payload = decode_token(credentials.credentials)
    user_id = payload.get("sub")
    if not user_id:
        raise UnauthorizedError()
    return AuthController(user_repo).get_user_by_id(int(user_id))


def get_admin_user(current_user: UserOut = Depends(get_current_user)) -> UserOut:
    if not current_user.is_admin:
        raise ForbiddenError()
    return current_user
