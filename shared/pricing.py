from abc import ABC, abstractmethod
from datetime import datetime
from typing import Protocol

from models.booking import RateType


class HasRates(Protocol):
    hourly_rate: float
    daily_rate: float
    monthly_rate: float


class PricingStrategy(ABC):
    @abstractmethod
    def calculate(self, zone: HasRates, start: datetime, end: datetime) -> float:
        ...


class HourlyPricing(PricingStrategy):
    def calculate(self, zone: HasRates, start: datetime, end: datetime) -> float:
        hours = (end - start).total_seconds() / 3600
        return round(zone.hourly_rate * hours, 2)


class DailyPricing(PricingStrategy):
    def calculate(self, zone: HasRates, start: datetime, end: datetime) -> float:
        days = (end - start).total_seconds() / 86400
        return round(zone.daily_rate * days, 2)


class MonthlyPricing(PricingStrategy):
    # 1 month = 30 days for simplicity
    def calculate(self, zone: HasRates, start: datetime, end: datetime) -> float:
        months = (end - start).total_seconds() / (86400 * 30)
        return round(zone.monthly_rate * months, 2)


_STRATEGIES: dict[RateType, PricingStrategy] = {
    RateType.HOURLY: HourlyPricing(),
    RateType.DAILY: DailyPricing(),
    RateType.MONTHLY: MonthlyPricing(),
}


def calculate_cost(zone: HasRates, start: datetime, end: datetime, rate_type: RateType) -> float:
    return _STRATEGIES[rate_type].calculate(zone, start, end)
