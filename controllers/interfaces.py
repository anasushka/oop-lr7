from abc import ABC, abstractmethod
from datetime import datetime
from typing import Any, List, Optional


class AbstractUserRepository(ABC):
    @abstractmethod
    def get_by_id(self, user_id: int) -> Any: ...

    @abstractmethod
    def get_by_email(self, email: str) -> Any: ...

    @abstractmethod
    def create(self, email: str, hashed_password: str, full_name: str, is_admin: bool = False) -> Any: ...


class AbstractZoneRepository(ABC):
    @abstractmethod
    def get_all(self, zone_type: Any = None, min_capacity: Optional[int] = None) -> List[Any]: ...

    @abstractmethod
    def get_by_id(self, zone_id: int) -> Any: ...

    @abstractmethod
    def create(self, data: Any) -> Any: ...


class AbstractBookingRepository(ABC):
    @abstractmethod
    def get_by_id(self, booking_id: int) -> Any: ...

    @abstractmethod
    def get_by_user(self, user_id: int) -> List[Any]: ...

    @abstractmethod
    def has_overlap(self, zone_id: int, start: datetime, end: datetime) -> bool: ...

    @abstractmethod
    def create(
        self,
        user_id: int,
        zone_id: int,
        start: datetime,
        end: datetime,
        rate_type: Any,
        total_cost: float,
    ) -> Any: ...

    @abstractmethod
    def cancel(self, booking: Any) -> Any: ...

    @abstractmethod
    def count_by_zone(self, zone_id: int) -> dict: ...
