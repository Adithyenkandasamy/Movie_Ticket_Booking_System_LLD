from abc import ABC, abstractmethod
from bookmyshow_python.models.ShowSeat import ShowSeat


class PricingStrategy(ABC):
    @abstractmethod
    def calculate_price(self, seats: list[ShowSeat]) -> float:
        pass
