from typing import List, Optional

from sqlalchemy.orm import Session

from clients.orm import ZoneDB
from controllers.interfaces import AbstractZoneRepository
from models.zone import ZoneCreate, ZoneType


class ZoneRepository(AbstractZoneRepository):
    def __init__(self, db: Session) -> None:
        self._db = db

    def get_all(self, zone_type: Optional[ZoneType] = None, min_capacity: Optional[int] = None) -> List[ZoneDB]:
        query = self._db.query(ZoneDB).filter(ZoneDB.is_active == True) 
        if zone_type:
            query = query.filter(ZoneDB.zone_type == zone_type)
        if min_capacity:
            query = query.filter(ZoneDB.capacity >= min_capacity)
        return query.all()

    def get_by_id(self, zone_id: int) -> Optional[ZoneDB]:
        return self._db.query(ZoneDB).filter(ZoneDB.id == zone_id).first()

    def create(self, data: ZoneCreate) -> ZoneDB:
        zone = ZoneDB(**data.model_dump())
        self._db.add(zone)
        self._db.commit()
        self._db.refresh(zone)
        return zone
