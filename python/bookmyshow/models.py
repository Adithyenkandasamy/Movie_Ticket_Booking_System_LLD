"""Domain models and enums for BookMyShow."""

from __future__ import annotations

import threading
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from enum import Enum

from bookmyshow.exceptions import InvalidStateException


class SeatCategory(Enum):
    SILVER = 150.0
    GOLD = 250.0
    PLATINUM = 400.0

    @property
    def price(self) -> float:
        return self.value


class BookingStatus(Enum):
    CREATED = "CREATED"
    CONFIRMED = "CONFIRMED"
    EXPIRED = "EXPIRED"
    CANCELLED = "CANCELLED"


class PaymentStatus(Enum):
    PENDING = "PENDING"
    SUCCESS = "SUCCESS"
    FAILED = "FAILED"


@dataclass(frozen=True)
class Payment:
    id: str
    booking_id: str
    user_id: str
    amount: float
    status: PaymentStatus
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


@dataclass(frozen=True)
class User:
    id: str
    name: str
    email: str


@dataclass(frozen=True)
class Movie:
    id: str
    name: str
    duration_in_minutes: int


@dataclass(frozen=True)
class Seat:
    id: str
    row_no: int
    seat_no: int
    seat_category: SeatCategory


@dataclass
class Theatre:
    id: str
    name: str
    city: str
    screens: list[Screen] = field(default_factory=list)

    def add_screen(self, screen: Screen) -> None:
        self.screens.append(screen)


@dataclass
class Screen:
    id: str
    name: str
    theatre: Theatre
    seats: list[Seat] = field(default_factory=list)

    def add_seat(self, seat: Seat) -> None:
        self.seats.append(seat)


@dataclass(frozen=True)
class Show:
    id: str
    movie: Movie
    screen: Screen
    start_time: datetime
    duration_in_seconds: int

    def __hash__(self) -> int:
        return hash(self.id)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Show):
            return False
        return self.id == other.id


@dataclass(frozen=True)
class SeatLock:
    seat: Seat
    show: Show
    timeout_in_seconds: int
    lock_time: datetime
    locked_by: str

    def is_lock_expired(self) -> bool:
        expiry = self.lock_time + timedelta(seconds=self.timeout_in_seconds)
        return datetime.now(timezone.utc) > expiry


class Booking:
    def __init__(self, booking_id: str, show: Show, user_id: str, seats_booked: list[Seat]) -> None:
        self.id = booking_id
        self.show = show
        self.user_id = user_id
        self.seats_booked: tuple[Seat, ...] = tuple(seats_booked)
        self.total_amount: float = sum(seat.seat_category.price for seat in seats_booked)
        self.booking_status: BookingStatus = BookingStatus.CREATED
        self._lock = threading.Lock()

    @property
    def is_confirmed(self) -> bool:
        return self.booking_status == BookingStatus.CONFIRMED

    def confirm_booking(self) -> None:
        with self._lock:
            if self.booking_status != BookingStatus.CREATED:
                raise InvalidStateException(
                    f"Cannot confirm booking in state: {self.booking_status.value}"
                )
            self.booking_status = BookingStatus.CONFIRMED

    def expire_booking(self) -> None:
        with self._lock:
            if self.booking_status != BookingStatus.CREATED:
                raise InvalidStateException(
                    f"Cannot expire booking in state: {self.booking_status.value}"
                )
            self.booking_status = BookingStatus.EXPIRED

    def cancel_booking(self) -> None:
        with self._lock:
            if self.booking_status in (BookingStatus.EXPIRED, BookingStatus.CANCELLED):
                raise InvalidStateException(
                    f"Cannot cancel booking in state: {self.booking_status.value}"
                )
            self.booking_status = BookingStatus.CANCELLED

    def __repr__(self) -> str:
        return (
            f"Booking(id='{self.id}', show='{self.show.id}', user='{self.user_id}', "
            f"seats={len(self.seats_booked)}, amount={self.total_amount:.2f}, "
            f"status={self.booking_status.value})"
        )
