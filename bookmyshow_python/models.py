"""Domain models for BookMyShow LLD."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone

from bookmyshow_python.enums import BookingStatus, SeatStatus, SeatType


@dataclass
class User:
    id: str
    name: str
    email: str


@dataclass
class Movie:
    id: str
    title: str
    duration_in_minutes: int


@dataclass
class Seat:
    id: str
    row_no: int
    seat_no: int
    seat_type: SeatType


@dataclass
class Screen:
    id: str
    name: str
    seats: list[Seat] = field(default_factory=list)


@dataclass
class Cinema:
    id: str
    name: str
    city: str
    screens: list[Screen] = field(default_factory=list)


@dataclass
class Show:
    id: str
    movie: Movie
    screen: Screen
    start_time: int
    end_time: int


@dataclass
class ShowSeat:
    id: str
    show_id: str
    seat: Seat
    status: SeatStatus = SeatStatus.AVAILABLE
    price: float = 0.0


@dataclass
class SeatLock:
    seat_id: str
    show_id: str
    locked_by_user_id: str
    lock_time: datetime
    timeout_in_seconds: int

    def is_expired(self) -> bool:
        return datetime.now(timezone.utc) > (
            self.lock_time + timedelta(seconds=self.timeout_in_seconds)
        )


@dataclass
class Booking:
    id: str
    user: User
    show: Show
    seats: list[ShowSeat] = field(default_factory=list)
    total_amount: float = 0.0
    status: BookingStatus = BookingStatus.PENDING
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
