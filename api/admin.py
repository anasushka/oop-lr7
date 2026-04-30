from typing import List

from fastapi import APIRouter, Depends

from api.dependencies import get_admin_user, get_booking_repo, get_zone_repo
from controllers.admin_controller import AdminController
from controllers.interfaces import AbstractBookingRepository, AbstractZoneRepository
from models.user import UserOut
from models.zone import OccupancyItem, ZoneCreate, ZoneOut
from shared.responses import ErrorResponse, SuccessResponse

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
    zone_repo: AbstractZoneRepository = Depends(get_zone_repo),
    booking_repo: AbstractBookingRepository = Depends(get_booking_repo),
    _: UserOut = Depends(get_admin_user),
):
    zone = AdminController(zone_repo, booking_repo).add_zone(data)
    return SuccessResponse(data=zone)


@router.get("/occupancy", response_model=SuccessResponse[List[OccupancyItem]], responses=_admin_responses)
def get_occupancy(
    zone_repo: AbstractZoneRepository = Depends(get_zone_repo),
    booking_repo: AbstractBookingRepository = Depends(get_booking_repo),
    _: UserOut = Depends(get_admin_user),
):
    occupancy = AdminController(zone_repo, booking_repo).get_occupancy()
    return SuccessResponse(data=occupancy)
