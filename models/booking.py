from datetime import datetime
from enum import Enum

from pydantic import BaseModel, model_validator
from sqlalchemy import Column, DateTime, Enum as SAEnum, Float, ForeignKey, Integer
from sqlalchemy.orm import relationship

from models.user import Base


class RateType(str, Enum):
    HOURLY = "hourly"
    DAILY = "daily"
    MONTHLY = "monthly"


class BookingStatus(str, Enum):
    ACTIVE = "active"
    CANCELLED = "cancelled"


class BookingDB(Base):
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    zone_id = Column(Integer, ForeignKey("zones.id"), nullable=False)
    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime, nullable=False)
    rate_type = Column(SAEnum(RateType), nullable=False)
    total_cost = Column(Float, nullable=False)
    status = Column(SAEnum(BookingStatus), default=BookingStatus.ACTIVE)
    created_at = Column(DateTime, default=datetime.utcnow)

    zone = relationship("ZoneDB", back_populates="bookings")


class BookingCreate(BaseModel):
    zone_id: int
    start_time: datetime
    end_time: datetime
    rate_type: RateType

    model_config = {
        "json_schema_extra": {
            "example": {
                "zone_id": 1,
                "start_time": "2026-05-01T09:00:00",
                "end_time": "2026-05-01T17:00:00",
                "rate_type": "hourly",
            }
        }
    }

    @model_validator(mode="after")
    def end_after_start(self) -> "BookingCreate":
        if self.end_time <= self.start_time:
            raise ValueError("end_time must be after start_time")
        return self


class BookingOut(BaseModel):
    id: int
    user_id: int
    zone_id: int
    start_time: datetime
    end_time: datetime
    rate_type: RateType
    total_cost: float
    status: BookingStatus
    created_at: datetime

    model_config = {"from_attributes": True}
