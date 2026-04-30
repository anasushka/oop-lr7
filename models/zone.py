from enum import Enum

from pydantic import BaseModel, field_validator


class ZoneType(str, Enum):
    WORKSPACE = "workspace"
    MEETING_ROOM = "meeting_room"
    OFFICE = "office"


class ZoneCreate(BaseModel):
    name: str
    zone_type: ZoneType
    capacity: int
    hourly_rate: float
    daily_rate: float
    monthly_rate: float

    model_config = {
        "json_schema_extra": {
            "example": {
                "name": "Open Space Desk 1",
                "zone_type": "workspace",
                "capacity": 4,
                "hourly_rate": 5.0,
                "daily_rate": 30.0,
                "monthly_rate": 450.0,
            }
        }
    }

    @field_validator("capacity")
    @classmethod
    def capacity_positive(cls, v: int) -> int:
        if v <= 0:
            raise ValueError("capacity must be positive")
        return v

    @field_validator("hourly_rate", "daily_rate", "monthly_rate")
    @classmethod
    def rates_positive(cls, v: float) -> float:
        if v <= 0:
            raise ValueError("rates must be positive")
        return v


class ZoneOut(BaseModel):
    id: int
    name: str
    zone_type: ZoneType
    capacity: int
    hourly_rate: float
    daily_rate: float
    monthly_rate: float
    is_active: bool

    model_config = {"from_attributes": True}


class OccupancyItem(BaseModel):
    zone_id: int
    zone_name: str
    total_bookings: int
    active_bookings: int
