from typing import List, Optional

from sqlalchemy.orm import Session

from clients.zone_repository import ZoneRepository
from models.zone import ZoneOut, ZoneType
from shared.errors import NotFoundError


class ZoneController:
    def __init__(self, db: Session) -> None:
        self._repo = ZoneRepository(db)

    def list_zones(self, zone_type: Optional[ZoneType] = None, min_capacity: Optional[int] = None) -> List[ZoneOut]:
        zones = self._repo.get_all(zone_type=zone_type, min_capacity=min_capacity)
        return [ZoneOut.model_validate(z) for z in zones]

    def get_zone(self, zone_id: int) -> ZoneOut:
        zone = self._repo.get_by_id(zone_id)
        if not zone or not zone.is_active:
            raise NotFoundError(f"Zone {zone_id} not found")
        return ZoneOut.model_validate(zone)
