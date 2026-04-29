from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from api.dependencies import get_admin_user
from clients.database import get_session
from controllers.admin_controller import AdminController
from models.user import UserDB
from models.zone import ZoneCreate, ZoneOut
from shared.responses import ErrorResponse, OccupancyItem, SuccessResponse

router = APIRouter()

_admin_responses = {
    401: {"model": ErrorResponse, "description": "Missing or invalid token"},
    403: {"model": ErrorResponse, "description": "Admin privileges required"},
}


@router.post(
    "/zones",
    response_model=SuccessResponse[ZoneOut],
    status_code=201,
    responses=_admin_responses,
)
def add_zone(
    data: ZoneCreate,
    db: Session = Depends(get_session),
    _: UserDB = Depends(get_admin_user),
):
    """Add a new coworking zone. Requires an admin account (`is_admin: true` on registration)."""
    zone = AdminController(db).add_zone(data)
    return SuccessResponse(data=zone)


@router.get("/occupancy", response_model=SuccessResponse[List[OccupancyItem]], responses=_admin_responses)
def get_occupancy(
    db: Session = Depends(get_session),
    _: UserDB = Depends(get_admin_user),
):
    """View total and active booking counts for every zone."""
    occupancy = AdminController(db).get_occupancy()
    return SuccessResponse(data=occupancy)
