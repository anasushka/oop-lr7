from datetime import datetime
from typing import List, Optional

from sqlalchemy import and_, or_
from sqlalchemy.orm import Session

from models.booking import BookingDB, BookingStatus, RateType


class BookingRepository:
    def __init__(self, db: Session) -> None:
        self._db = db

    def get_by_id(self, booking_id: int) -> Optional[BookingDB]:
        return self._db.query(BookingDB).filter(BookingDB.id == booking_id).first()

    def get_by_user(self, user_id: int) -> List[BookingDB]:
        return self._db.query(BookingDB).filter(BookingDB.user_id == user_id).all()

    def has_overlap(self, zone_id: int, start: datetime, end: datetime, exclude_id: Optional[int] = None) -> bool:
        """True if an active booking for zone_id overlaps [start, end)."""
        query = (
            self._db.query(BookingDB)
            .filter(
                BookingDB.zone_id == zone_id,
                BookingDB.status == BookingStatus.ACTIVE,
                or_(
                    and_(BookingDB.start_time < end, BookingDB.end_time > start),
                ),
            )
        )
        if exclude_id:
            query = query.filter(BookingDB.id != exclude_id)
        return query.first() is not None

    def create(
        self,
        user_id: int,
        zone_id: int,
        start: datetime,
        end: datetime,
        rate_type: RateType,
        total_cost: float,
    ) -> BookingDB:
        booking = BookingDB(
            user_id=user_id,
            zone_id=zone_id,
            start_time=start,
            end_time=end,
            rate_type=rate_type,
            total_cost=total_cost,
        )
        self._db.add(booking)
        self._db.commit()
        self._db.refresh(booking)
        return booking

    def cancel(self, booking: BookingDB) -> BookingDB:
        booking.status = BookingStatus.CANCELLED
        self._db.commit()
        self._db.refresh(booking)
        return booking

    def count_by_zone(self, zone_id: int) -> dict:
        total = self._db.query(BookingDB).filter(BookingDB.zone_id == zone_id).count()
        active = (
            self._db.query(BookingDB)
            .filter(BookingDB.zone_id == zone_id, BookingDB.status == BookingStatus.ACTIVE)
            .count()
        )
        return {"total": total, "active": active}
