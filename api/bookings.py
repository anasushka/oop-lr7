from typing import List

from fastapi import APIRouter, Depends

from api.dependencies import get_booking_repo, get_current_user, get_zone_repo
from controllers.booking_controller import BookingController
from controllers.interfaces import AbstractBookingRepository, AbstractZoneRepository
from models.booking import BookingCreate, BookingOut
from models.user import UserOut
from shared.responses import ErrorResponse, SuccessResponse

router = APIRouter()

_auth_responses = {
    401: {"model": ErrorResponse, "description": "Missing or invalid token"},
    403: {"model": ErrorResponse, "description": "Not authenticated"},
}


@router.get("", response_model=SuccessResponse[List[BookingOut]], responses=_auth_responses)
def list_my_bookings(
    booking_repo: AbstractBookingRepository = Depends(get_booking_repo),
    zone_repo: AbstractZoneRepository = Depends(get_zone_repo),
    current_user: UserOut = Depends(get_current_user),
):
    bookings = BookingController(booking_repo, zone_repo).list_user_bookings(current_user.id)
    return SuccessResponse(data=bookings)


@router.post(
    "",
    response_model=SuccessResponse[BookingOut],
    status_code=201,
    responses={
        **_auth_responses,
        404: {"model": ErrorResponse, "description": "Zone not found"},
        409: {"model": ErrorResponse, "description": "Zone already booked for this time slot"},
    },
)
def create_booking(
    data: BookingCreate,
    booking_repo: AbstractBookingRepository = Depends(get_booking_repo),
    zone_repo: AbstractZoneRepository = Depends(get_zone_repo),
    current_user: UserOut = Depends(get_current_user),
):
    booking = BookingController(booking_repo, zone_repo).create_booking(current_user.id, data)
    return SuccessResponse(data=booking)


@router.delete(
    "/{booking_id}",
    response_model=SuccessResponse[BookingOut],
    responses={
        **_auth_responses,
        403: {"model": ErrorResponse, "description": "Cannot cancel another user's booking"},
        404: {"model": ErrorResponse, "description": "Booking not found"},
    },
)
def cancel_booking(
    booking_id: int,
    booking_repo: AbstractBookingRepository = Depends(get_booking_repo),
    zone_repo: AbstractZoneRepository = Depends(get_zone_repo),
    current_user: UserOut = Depends(get_current_user),
):
    booking = BookingController(booking_repo, zone_repo).cancel_booking(
        booking_id, current_user.id, current_user.is_admin
    )
    return SuccessResponse(data=booking)
