from typing import List

from controllers.interfaces import AbstractBookingRepository, AbstractZoneRepository
from models.zone import OccupancyItem, ZoneCreate, ZoneOut


class AdminController:
    def __init__(self, zone_repo: AbstractZoneRepository, booking_repo: AbstractBookingRepository) -> None:
        self._zones = zone_repo
        self._bookings = booking_repo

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
