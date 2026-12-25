from dataclasses import dataclass, field
from datetime import datetime, timezone

from bookmyshow_python.enums.BookingStatus import BookingStatus
from bookmyshow_python.models.Show import Show
from bookmyshow_python.models.ShowSeat import ShowSeat
from bookmyshow_python.models.User import User


@dataclass
class Booking:
    id: str
    user: User
    show: Show
    seats: list[ShowSeat] = field(default_factory=list)
    total_amount: float = 0.0
    status: BookingStatus = BookingStatus.PENDING
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
