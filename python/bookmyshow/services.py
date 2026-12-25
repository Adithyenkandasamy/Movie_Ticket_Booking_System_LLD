"""Service layer for BookMyShow."""

from __future__ import annotations

import threading
import uuid
from datetime import datetime

from bookmyshow.exceptions import (
    BadRequestException,
    NotFoundException,
    SeatPermanentlyUnavailableException,
)
from bookmyshow.models import Booking, Movie, Payment, PaymentStatus, Screen, Seat, SeatCategory, Show, Theatre
from bookmyshow.providers import SeatLockProvider


class MovieService:
    def __init__(self) -> None:
        self._movies: dict[str, Movie] = {}
        self._lock = threading.Lock()

    def create_movie(self, movie_name: str, duration_in_minutes: int) -> Movie:
        movie_id = str(uuid.uuid4())
        movie = Movie(id=movie_id, name=movie_name, duration_in_minutes=duration_in_minutes)
        with self._lock:
            self._movies[movie_id] = movie
        return movie

    def get_movie(self, movie_id: str) -> Movie:
        movie = self._movies.get(movie_id)
        if movie is None:
            raise NotFoundException(f"Movie not found with id: {movie_id}")
        return movie

    def search_movies_by_name(self, query: str) -> list[Movie]:
        normalized = query.lower()
        return [m for m in self._movies.values() if normalized in m.name.lower()]


class TheatreService:
    def __init__(self) -> None:
        self._theatres: dict[str, Theatre] = {}
        self._screens: dict[str, Screen] = {}
        self._seats: dict[str, Seat] = {}
        self._lock = threading.Lock()

    def create_theatre(self, theatre_name: str, city: str) -> Theatre:
        theatre_id = str(uuid.uuid4())
        theatre = Theatre(id=theatre_id, name=theatre_name, city=city)
        with self._lock:
            self._theatres[theatre_id] = theatre
        return theatre

    def create_screen_in_theatre(self, screen_name: str, theatre: Theatre) -> Screen:
        screen_id = str(uuid.uuid4())
        screen = Screen(id=screen_id, name=screen_name, theatre=theatre)
        with self._lock:
            theatre.add_screen(screen)
            self._screens[screen_id] = screen
        return screen

    def create_seat_in_screen(
        self, row_no: int, seat_no: int, category: SeatCategory, screen: Screen
    ) -> Seat:
        seat_id = str(uuid.uuid4())
        seat = Seat(id=seat_id, row_no=row_no, seat_no=seat_no, seat_category=category)
        with self._lock:
            screen.add_seat(seat)
            self._seats[seat_id] = seat
        return seat

    def get_theatre(self, theatre_id: str) -> Theatre:
        theatre = self._theatres.get(theatre_id)
        if theatre is None:
            raise NotFoundException(f"Theatre not found with id: {theatre_id}")
        return theatre

    def get_screen(self, screen_id: str) -> Screen:
        screen = self._screens.get(screen_id)
        if screen is None:
            raise NotFoundException(f"Screen not found with id: {screen_id}")
        return screen

    def get_seat(self, seat_id: str) -> Seat:
        seat = self._seats.get(seat_id)
        if seat is None:
            raise NotFoundException(f"Seat not found with id: {seat_id}")
        return seat

    def get_theatres_by_city(self, city: str) -> list[Theatre]:
        return [t for t in self._theatres.values() if t.city.lower() == city.lower()]


class ShowService:
    def __init__(self) -> None:
        self._shows: dict[str, Show] = {}
        self._lock = threading.Lock()

    def create_show(
        self, movie: Movie, screen: Screen, start_time: datetime, duration_in_seconds: int
    ) -> Show:
        show_id = str(uuid.uuid4())
        show = Show(
            id=show_id,
            movie=movie,
            screen=screen,
            start_time=start_time,
            duration_in_seconds=duration_in_seconds,
        )
        with self._lock:
            self._shows[show_id] = show
        return show

    def get_show(self, show_id: str) -> Show:
        show = self._shows.get(show_id)
        if show is None:
            raise NotFoundException(f"Show not found with id: {show_id}")
        return show

    def get_shows_for_screen(self, screen: Screen) -> list[Show]:
        return [s for s in self._shows.values() if s.screen.id == screen.id]

    def get_shows_for_movie_in_city(self, movie_id: str, city: str) -> list[Show]:
        return [
            s
            for s in self._shows.values()
            if s.movie.id == movie_id and s.screen.theatre.city.lower() == city.lower()
        ]


class BookingService:
    def __init__(self, seat_lock_provider: SeatLockProvider) -> None:
        self._bookings: dict[str, Booking] = {}
        self._seat_lock_provider = seat_lock_provider
        self._lock = threading.Lock()

    def create_booking(self, user_id: str, show: Show, seats: list[Seat]) -> Booking:
        if not seats:
            raise BadRequestException("At least one seat must be selected")

        booked_seats = set(self.get_booked_seats(show))
        for seat in seats:
            if seat in booked_seats:
                raise SeatPermanentlyUnavailableException(
                    f"Seat {seat.id} is already permanently booked for show {show.id}"
                )

        # Acquire temporary lock (raises SeatTemporarilyUnavailableException on conflict)
        self._seat_lock_provider.lock_seats(show, seats, user_id)

        booking_id = str(uuid.uuid4())
        booking = Booking(booking_id=booking_id, show=show, user_id=user_id, seats_booked=seats)
        with self._lock:
            self._bookings[booking_id] = booking
        return booking

    def get_booking(self, booking_id: str) -> Booking:
        booking = self._bookings.get(booking_id)
        if booking is None:
            raise NotFoundException(f"Booking not found with id: {booking_id}")
        return booking

    def get_booked_seats(self, show: Show) -> list[Seat]:
        with self._lock:
            bookings_snapshot = list(self._bookings.values())
        return [
            seat
            for booking in bookings_snapshot
            if booking.show == show and booking.is_confirmed
            for seat in booking.seats_booked
        ]

    def confirm_booking(self, booking: Booking, user_id: str) -> None:
        if booking.user_id != user_id:
            raise BadRequestException(f"Booking does not belong to user: {user_id}")
        for seat in booking.seats_booked:
            if not self._seat_lock_provider.validate_lock(booking.show, seat, user_id):
                booking.expire_booking()
                raise BadRequestException(f"Seat lock expired or invalid for seat: {seat.id}")
        booking.confirm_booking()
        self._seat_lock_provider.unlock_seats(booking.show, list(booking.seats_booked), user_id)

    def cancel_booking(self, booking_id: str, user_id: str) -> None:
        booking = self.get_booking(booking_id)
        if booking.user_id != user_id:
            raise BadRequestException(f"Booking does not belong to user: {user_id}")
        booking.cancel_booking()
        self._seat_lock_provider.unlock_seats(booking.show, list(booking.seats_booked), user_id)


class SeatAvailabilityService:
    def __init__(
        self, booking_service: BookingService, seat_lock_provider: SeatLockProvider
    ) -> None:
        self._booking_service = booking_service
        self._seat_lock_provider = seat_lock_provider

    def get_available_seats(self, show: Show) -> list[Seat]:
        unavailable = set(self._booking_service.get_booked_seats(show))
        unavailable.update(self._seat_lock_provider.get_locked_seats(show))
        return [seat for seat in show.screen.seats if seat not in unavailable]


class PaymentsService:
    def __init__(
        self,
        allowed_retries: int,
        seat_lock_provider: SeatLockProvider,
        booking_service: BookingService,
    ) -> None:
        self._allowed_retries = allowed_retries
        self._seat_lock_provider = seat_lock_provider
        self._booking_service = booking_service
        self._booking_failures: dict[str, int] = {}
        self._payments: dict[str, list[Payment]] = {}
        self._lock = threading.Lock()

    def process_payment_success(self, booking: Booking, user_id: str) -> Payment:
        self._booking_service.confirm_booking(booking, user_id)
        payment = Payment(
            id=str(uuid.uuid4()),
            booking_id=booking.id,
            user_id=user_id,
            amount=booking.total_amount,
            status=PaymentStatus.SUCCESS,
        )
        with self._lock:
            self._payments.setdefault(booking.id, []).append(payment)
        return payment

    def process_payment_failed(self, booking: Booking, user_id: str) -> Payment:
        if booking.user_id != user_id:
            raise BadRequestException(f"Booking does not belong to user: {user_id}")

        payment = Payment(
            id=str(uuid.uuid4()),
            booking_id=booking.id,
            user_id=user_id,
            amount=booking.total_amount,
            status=PaymentStatus.FAILED,
        )
        with self._lock:
            failures = self._booking_failures.get(booking.id, 0) + 1
            self._booking_failures[booking.id] = failures
            self._payments.setdefault(booking.id, []).append(payment)

        if failures > self._allowed_retries:
            self._seat_lock_provider.unlock_seats(
                booking.show, list(booking.seats_booked), user_id
            )
            booking.expire_booking()
        return payment

    def get_failure_count(self, booking: Booking) -> int:
        return self._booking_failures.get(booking.id, 0)

    def get_payments_for_booking(self, booking_id: str) -> list[Payment]:
        with self._lock:
            return list(self._payments.get(booking_id, []))
