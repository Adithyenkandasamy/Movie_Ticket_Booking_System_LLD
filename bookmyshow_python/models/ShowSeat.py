from dataclasses import dataclass
from bookmyshow_python.enums.SeatStatus import SeatStatus
from bookmyshow_python.models.Seat import Seat


@dataclass
class ShowSeat:
    id: str
    show_id: str
    seat: Seat
    status: SeatStatus = SeatStatus.AVAILABLE
    price: float = 0.0
