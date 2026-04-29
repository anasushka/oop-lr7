from typing import List

from sqlalchemy.orm import Session

from clients.booking_repository import BookingRepository
from clients.zone_repository import ZoneRepository
from models.booking import BookingCreate, BookingOut
from shared.errors import ConflictError, ForbiddenError, NotFoundError
from shared.pricing import calculate_cost


class BookingController:
    def __init__(self, db: Session) -> None:
        self._bookings = BookingRepository(db)
        self._zones = ZoneRepository(db)

    def list_user_bookings(self, user_id: int) -> List[BookingOut]:
        return [BookingOut.model_validate(b) for b in self._bookings.get_by_user(user_id)]

    def create_booking(self, user_id: int, data: BookingCreate) -> BookingOut:
        zone = self._zones.get_by_id(data.zone_id)
        if not zone or not zone.is_active:
            raise NotFoundError(f"Zone {data.zone_id} not found")

        if self._bookings.has_overlap(data.zone_id, data.start_time, data.end_time):
            raise ConflictError("Zone is already booked for the requested time slot")

        cost = calculate_cost(zone, data.start_time, data.end_time, data.rate_type)
        booking = self._bookings.create(
            user_id=user_id,
            zone_id=data.zone_id,
            start=data.start_time,
            end=data.end_time,
            rate_type=data.rate_type,
            total_cost=cost,
        )
        return BookingOut.model_validate(booking)

    def cancel_booking(self, booking_id: int, user_id: int, is_admin: bool) -> BookingOut:
        booking = self._bookings.get_by_id(booking_id)
        if not booking:
            raise NotFoundError(f"Booking {booking_id} not found")
        if not is_admin and booking.user_id != user_id:
            raise ForbiddenError("Cannot cancel another user's booking")
        return BookingOut.model_validate(self._bookings.cancel(booking))
