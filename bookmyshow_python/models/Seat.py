from dataclasses import dataclass
from bookmyshow_python.enums.SeatType import SeatType


@dataclass
class Seat:
    id: str
    row_no: int
    seat_no: int
    seat_type: SeatType
