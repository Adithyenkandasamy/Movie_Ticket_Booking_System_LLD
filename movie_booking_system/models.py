"""Core domain models for the Movie Booking System."""

from __future__ import annotations

import threading
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from enum import Enum

from movie_booking_system.exceptions import InvalidBookingStateError


class SeatCategory(Enum):
    SILVER = 150.0
    GOLD = 250.0
    RECLINER = 450.0

    @property
    def default_price(self) -> float:
        return self.value


class SeatState(Enum):
    FREE = "FREE"
    LOCKED = "LOCKED"
    RESERVED = "RESERVED"


class BookingStatus(Enum):
    PENDING = "PENDING"
    CONFIRMED = "CONFIRMED"
    CANCELLED = "CANCELLED"
    EXPIRED = "EXPIRED"


@dataclass(frozen=True)
class User:
    user_id: str
    name: str
    email: str


@dataclass(frozen=True)
class Movie:
    movie_id: str
    title: str
    duration_minutes: int
    genre: str
    language: str


@dataclass(frozen=True)
class Seat:
    seat_id: str
    row: int
    column: int
    seat_category: SeatCategory


@dataclass
class Screen:
    screen_id: str
    screen_number: int
    seats: list[Seat] = field(default_factory=list)

    def add_seat(self, seat: Seat) -> None:
        self.seats.append(seat)


@dataclass
class Theatre:
    theatre_id: str
    name: str
    city: str
    screens: list[Screen] = field(default_factory=list)

    def add_screen(self, screen: Screen) -> None:
        self.screens.append(screen)


@dataclass
class Show:
    show_id: str
    movie: Movie
    theatre: Theatre
    screen: Screen
    start_time: datetime
    end_time: datetime
    show_seats: dict[str, ShowSeat] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not self.show_seats:
            for seat in self.screen.seats:
                show_seat_id = f"{self.show_id}:{seat.seat_id}"
                self.show_seats[seat.seat_id] = ShowSeat(
                    show_seat_id=show_seat_id,
                    show_id=self.show_id,
                    seat=seat,
                    price=seat.seat_category.default_price,
                    seat_state=SeatState.FREE,
                )


@dataclass
class ShowSeat:
    show_seat_id: str
    show_id: str
    seat: Seat
    price: float
    seat_state: SeatState = SeatState.FREE


@dataclass(frozen=True)
class SeatLock:
    show_id: str
    seats: tuple[ShowSeat, ...]
    locked_by: User
    lock_time: datetime
    timeout_seconds: int

    def is_expired(self) -> bool:
        return datetime.now(timezone.utc) > (
            self.lock_time + timedelta(seconds=self.timeout_seconds)
        )


@dataclass(frozen=True)
class PaymentDetails:
    payment_id: str
    method: str
    amount: float
    paid_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


class Booking:
    def __init__(
        self,
        booking_id: str,
        user: User,
        show: Show,
        booked_seats: list[ShowSeat],
    ) -> None:
        self.booking_id = booking_id
        self.user = user
        self.show = show
        self.booked_seats: tuple[ShowSeat, ...] = tuple(booked_seats)
        self.amount: float = sum(s.price for s in booked_seats)
        self.booking_status: BookingStatus = BookingStatus.PENDING
        self.payment_details: PaymentDetails | None = None
        self._lock = threading.Lock()

    def confirm(self, payment_details: PaymentDetails) -> None:
        with self._lock:
            if self.booking_status != BookingStatus.PENDING:
                raise InvalidBookingStateError(
                    f"Cannot confirm booking in state {self.booking_status.value}"
                )
            self.payment_details = payment_details
            self.booking_status = BookingStatus.CONFIRMED

    def cancel(self) -> None:
        with self._lock:
            if self.booking_status in (BookingStatus.CANCELLED, BookingStatus.EXPIRED):
                raise InvalidBookingStateError(
                    f"Cannot cancel booking in state {self.booking_status.value}"
                )
            self.booking_status = BookingStatus.CANCELLED

    def expire(self) -> None:
        with self._lock:
            if self.booking_status != BookingStatus.PENDING:
                raise InvalidBookingStateError(
                    f"Cannot expire booking in state {self.booking_status.value}"
                )
            self.booking_status = BookingStatus.EXPIRED

    def __repr__(self) -> str:
        return (
            f"Booking(id='{self.booking_id}', user='{self.user.name}', "
            f"movie='{self.show.movie.title}', seats={len(self.booked_seats)}, "
            f"amount={self.amount:.2f}, status={self.booking_status.value})"
        )
