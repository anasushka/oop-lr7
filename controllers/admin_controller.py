from typing import List

from sqlalchemy.orm import Session

from clients.booking_repository import BookingRepository
from clients.zone_repository import ZoneRepository
from models.zone import ZoneCreate, ZoneOut
from shared.responses import OccupancyItem


class AdminController:
    def __init__(self, db: Session) -> None:
        self._zones = ZoneRepository(db)
        self._bookings = BookingRepository(db)

    def add_zone(self, data: ZoneCreate) -> ZoneOut:
        zone = self._zones.create(data)
        return ZoneOut.model_validate(zone)

    def get_occupancy(self) -> List[OccupancyItem]:
        zones = self._zones.get_all()
        result = []
        for zone in zones:
            counts = self._bookings.count_by_zone(zone.id)
            result.append(
                OccupancyItem(
                    zone_id=zone.id,
                    zone_name=zone.name,
                    total_bookings=counts["total"],
                    active_bookings=counts["active"],
                )
            )
        return result
