from controllers.interfaces import AbstractUserRepository
from models.user import TokenOut, UserCreate, UserOut
from shared.errors import ConflictError, UnauthorizedError
from shared.security import create_access_token, hash_password, verify_password


class AuthController:
    def __init__(self, user_repo: AbstractUserRepository) -> None:
        self._repo = user_repo

    def register(self, data: UserCreate) -> UserOut:
        if self._repo.get_by_email(data.email):
            raise ConflictError("Email already registered")
        user = self._repo.create(
            email=data.email,
            hashed_password=hash_password(data.password),
            full_name=data.full_name,
            is_admin=data.is_admin,
        )
        return UserOut.model_validate(user)

    def login(self, email: str, password: str) -> TokenOut:
        user = self._repo.get_by_email(email)
        if not user or not verify_password(password, user.hashed_password):
            raise UnauthorizedError("Invalid credentials")
        token = create_access_token(subject=str(user.id), extra={"is_admin": user.is_admin})
        return TokenOut(access_token=token)

    def get_user_by_id(self, user_id: int) -> UserOut:
        user = self._repo.get_by_id(user_id)
        if not user:
            raise UnauthorizedError("User not found")
        return UserOut.model_validate(user)
