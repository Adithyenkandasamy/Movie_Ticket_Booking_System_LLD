"""Core services for catalog, shows, and bookings."""

from __future__ import annotations

import threading
import uuid
from datetime import datetime, timedelta

from movie_booking_system.exceptions import EntityNotFoundError, PaymentFailedError
from movie_booking_system.lock_manager import LockManager
from movie_booking_system.models import (
    Booking,
    BookingStatus,
    Movie,
    Screen,
    Seat,
    SeatCategory,
    Show,
    ShowSeat,
    Theatre,
    User,
)
from movie_booking_system.payment import PaymentStrategy


class CatalogService:
    def __init__(self) -> None:
        self._movies: dict[str, Movie] = {}
        self._theatres: dict[str, Theatre] = {}
        self._shows: dict[str, Show] = {}
        self._lock = threading.Lock()

    def add_movie(
        self, title: str, duration_minutes: int, genre: str, language: str
    ) -> Movie:
        movie = Movie(
            movie_id=str(uuid.uuid4()),
            title=title,
            duration_minutes=duration_minutes,
            genre=genre,
            language=language,
        )
        with self._lock:
            self._movies[movie.movie_id] = movie
        return movie

    def add_theatre(self, name: str, city: str) -> Theatre:
        theatre = Theatre(theatre_id=str(uuid.uuid4()), name=name, city=city)
        with self._lock:
            self._theatres[theatre.theatre_id] = theatre
        return theatre

    def add_screen(self, theatre: Theatre, screen_number: int) -> Screen:
        screen = Screen(screen_id=str(uuid.uuid4()), screen_number=screen_number)
        theatre.add_screen(screen)
        return screen

    def add_seat(
        self, screen: Screen, row: int, column: int, category: SeatCategory
    ) -> Seat:
        seat = Seat(
            seat_id=f"R{row}C{column}",
            row=row,
            column=column,
            seat_category=category,
        )
        screen.add_seat(seat)
        return seat

    def create_show(
        self, movie: Movie, theatre: Theatre, screen: Screen, start_time: datetime
    ) -> Show:
        end_time = start_time + timedelta(minutes=movie.duration_minutes)
        show = Show(
            show_id=str(uuid.uuid4()),
            movie=movie,
            theatre=theatre,
            screen=screen,
            start_time=start_time,
            end_time=end_time,
        )
        with self._lock:
            self._shows[show.show_id] = show
        return show

    def get_shows_by_movie_and_city(self, movie_title: str, city: str) -> list[Show]:
        return [
            show
            for show in self._shows.values()
            if show.movie.title.lower() == movie_title.lower()
            and show.theatre.city.lower() == city.lower()
        ]

    def get_show(self, show_id: str) -> Show:
        show = self._shows.get(show_id)
        if show is None:
            raise EntityNotFoundError(f"Show not found: {show_id}")
        return show


class BookingService:
    def __init__(self, lock_manager: LockManager) -> None:
        self._lock_manager = lock_manager
        self._bookings: dict[str, Booking] = {}
        self._lock = threading.Lock()

    def get_available_seats(self, show: Show) -> list[ShowSeat]:
        return self._lock_manager.get_available_seats(show)

    def initiate_booking(self, user: User, show: Show, seat_ids: list[str]) -> Booking:
        show_seats: list[ShowSeat] = []
        for seat_id in seat_ids:
            ss = show.show_seats.get(seat_id)
            if ss is None:
                raise EntityNotFoundError(f"Seat {seat_id} does not exist in show {show.show_id}")
            show_seats.append(ss)

        # Acquire temporary lock (atomic all-or-nothing)
        self._lock_manager.lock_seats(show, show_seats, user)

        booking = Booking(
            booking_id=str(uuid.uuid4()),
            user=user,
            show=show,
            booked_seats=show_seats,
        )
        with self._lock:
            self._bookings[booking.booking_id] = booking
        return booking

    def confirm_booking(
        self, booking_id: str, user: User, payment_strategy: PaymentStrategy
    ) -> Booking:
        booking = self.get_booking(booking_id)
        if booking.user != user:
            raise EntityNotFoundError("Booking does not belong to user")

        try:
            payment_details = payment_strategy.pay(booking.amount)
        except PaymentFailedError:
            self._lock_manager.unlock_seats(
                booking.show, list(booking.booked_seats), user
            )
            booking.expire()
            raise

        try:
            self._lock_manager.confirm_seats(
                booking.show, list(booking.booked_seats), user
            )
        except Exception:
            booking.expire()
            raise

        booking.confirm(payment_details)
        return booking

    def cancel_booking(self, booking_id: str, user: User) -> Booking:
        booking = self.get_booking(booking_id)
        if booking.user != user:
            raise EntityNotFoundError("Booking does not belong to user")

        was_confirmed = booking.booking_status == BookingStatus.CONFIRMED
        booking.cancel()
        if was_confirmed:
            self._lock_manager.release_reserved_seats(
                booking.show, list(booking.booked_seats)
            )
        else:
            self._lock_manager.unlock_seats(
                booking.show, list(booking.booked_seats), user
            )
        return booking

    def get_booking(self, booking_id: str) -> Booking:
        booking = self._bookings.get(booking_id)
        if booking is None:
            raise EntityNotFoundError(f"Booking not found: {booking_id}")
        return booking
