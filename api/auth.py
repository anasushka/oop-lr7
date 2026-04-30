from fastapi import APIRouter, Depends

from api.dependencies import get_user_repo
from controllers.auth_controller import AuthController
from controllers.interfaces import AbstractUserRepository
from models.user import TokenOut, UserCreate, UserLogin, UserOut
from shared.responses import ErrorResponse, SuccessResponse

router = APIRouter()


@router.post(
    "/register",
    response_model=SuccessResponse[UserOut],
    status_code=201,
    responses={409: {"model": ErrorResponse, "description": "Email already registered"}},
)
def register(data: UserCreate, user_repo: AbstractUserRepository = Depends(get_user_repo)):
    user = AuthController(user_repo).register(data)
    return SuccessResponse(data=user)


@router.post(
    "/login",
    response_model=SuccessResponse[TokenOut],
    responses={401: {"model": ErrorResponse, "description": "Invalid credentials"}},
)
def login(data: UserLogin, user_repo: AbstractUserRepository = Depends(get_user_repo)):
    token = AuthController(user_repo).login(data.email, data.password)
    return SuccessResponse(data=token)
