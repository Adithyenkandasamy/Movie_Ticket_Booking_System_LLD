from bookmyshow_python.models.ShowSeat import ShowSeat
from bookmyshow_python.strategies.PricingStrategy import PricingStrategy


class DefaultPricingStrategy(PricingStrategy):
    def calculate_price(self, seats: list[ShowSeat]) -> float:
        return sum(seat.price for seat in seats)
