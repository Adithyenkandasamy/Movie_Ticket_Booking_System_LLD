from abc import ABC, abstractmethod
from bookmyshow_python.models.Seat import Seat
from bookmyshow_python.models.Show import Show
from bookmyshow_python.models.User import User


class SeatLockProvider(ABC):
    @abstractmethod
    def lock_seats(self, show: Show, seats: list[Seat], user: User) -> None:
        pass

    @abstractmethod
    def unlock_seats(self, show: Show, seats: list[Seat], user: User) -> None:
        pass

    @abstractmethod
    def validate_lock(self, show: Show, seat: Seat, user: User) -> bool:
        pass
