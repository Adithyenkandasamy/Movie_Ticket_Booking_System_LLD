"""Pricing strategies for BookMyShow LLD."""

from __future__ import annotations

from abc import ABC, abstractmethod

from bookmyshow_python.models import ShowSeat


class PricingStrategy(ABC):
    @abstractmethod
    def calculate_price(self, seats: list[ShowSeat]) -> float:
        pass


class DefaultPricingStrategy(PricingStrategy):
    def calculate_price(self, seats: list[ShowSeat]) -> float:
        return sum(seat.price for seat in seats)


class WeekendPricingStrategy(PricingStrategy):
    def __init__(self, surge_multiplier: float) -> None:
        self._surge_multiplier = surge_multiplier

    def calculate_price(self, seats: list[ShowSeat]) -> float:
        base_price = sum(seat.price for seat in seats)
        return base_price * self._surge_multiplier
