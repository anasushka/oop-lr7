from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from api.dependencies import get_current_user
from clients.database import get_session
from controllers.booking_controller import BookingController
from models.booking import BookingCreate, BookingOut
from models.user import UserDB
from shared.responses import ErrorResponse, SuccessResponse

router = APIRouter()

_auth_responses = {
    401: {"model": ErrorResponse, "description": "Missing or invalid token"},
    403: {"model": ErrorResponse, "description": "Not authenticated"},
}


@router.get("", response_model=SuccessResponse[List[BookingOut]], responses=_auth_responses)
def list_my_bookings(
    db: Session = Depends(get_session),
    current_user: UserDB = Depends(get_current_user),
):
    """List all bookings belonging to the current user."""
    bookings = BookingController(db).list_user_bookings(current_user.id)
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
    db: Session = Depends(get_session),
    current_user: UserDB = Depends(get_current_user),
):
    """Book a zone for a specific time slot. Cost is calculated automatically from the chosen rate type."""
    booking = BookingController(db).create_booking(current_user.id, data)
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
    db: Session = Depends(get_session),
    current_user: UserDB = Depends(get_current_user),
):
    """Cancel a booking. Users can only cancel their own bookings; admins can cancel any."""
    booking = BookingController(db).cancel_booking(booking_id, current_user.id, current_user.is_admin)
    return SuccessResponse(data=booking)
