from typing import Generic, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class SuccessResponse(BaseModel, Generic[T]):
    success: bool = True
    data: T


class ErrorResponse(BaseModel):
    success: bool = False
    detail: str


class OccupancyItem(BaseModel):
    zone_id: int
    zone_name: str
    total_bookings: int
    active_bookings: int
