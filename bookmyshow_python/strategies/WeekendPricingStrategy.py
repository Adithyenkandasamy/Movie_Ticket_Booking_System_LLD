from bookmyshow_python.models.ShowSeat import ShowSeat
from bookmyshow_python.strategies.PricingStrategy import PricingStrategy


class WeekendPricingStrategy(PricingStrategy):
    def __init__(self, surge_multiplier: float) -> None:
        self._surge_multiplier = surge_multiplier

    def calculate_price(self, seats: list[ShowSeat]) -> float:
        base_price = sum(seat.price for seat in seats)
        return base_price * self._surge_multiplier
