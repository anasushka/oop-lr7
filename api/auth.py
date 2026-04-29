from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from clients.database import get_session
from controllers.auth_controller import AuthController
from models.user import TokenOut, UserCreate, UserLogin, UserOut
from shared.responses import ErrorResponse, SuccessResponse

router = APIRouter()


@router.post(
    "/register",
    response_model=SuccessResponse[UserOut],
    status_code=201,
    responses={409: {"model": ErrorResponse, "description": "Email already registered"}},
)
def register(data: UserCreate, db: Session = Depends(get_session)):
    """Register a new user. Set `is_admin: true` to create an administrator account."""
    user = AuthController(db).register(data)
    return SuccessResponse(data=user)


@router.post(
    "/login",
    response_model=SuccessResponse[TokenOut],
    responses={401: {"model": ErrorResponse, "description": "Invalid credentials"}},
)
def login(data: UserLogin, db: Session = Depends(get_session)):
    """Authenticate and receive a JWT token. Use this token in the Authorize button above."""
    token = AuthController(db).login(data.email, data.password)
    return SuccessResponse(data=token)
