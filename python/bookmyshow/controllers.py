"""Controller facade layer for BookMyShow."""

from __future__ import annotations

from datetime import datetime

from bookmyshow.models import Booking, Movie, SeatCategory, Show, Theatre
from bookmyshow.services import (
    BookingService,
    MovieService,
    PaymentsService,
    SeatAvailabilityService,
    ShowService,
    TheatreService,
)


class MovieController:
    def __init__(self, movie_service: MovieService) -> None:
        self._movie_service = movie_service

    def create_movie(self, movie_name: str, duration_in_minutes: int) -> str:
        return self._movie_service.create_movie(movie_name, duration_in_minutes).id

    def get_movie(self, movie_id: str) -> Movie:
        return self._movie_service.get_movie(movie_id)

    def search_movies(self, query: str) -> list[Movie]:
        return self._movie_service.search_movies_by_name(query)


class TheatreController:
    def __init__(self, theatre_service: TheatreService) -> None:
        self._theatre_service = theatre_service

    def create_theatre(self, theatre_name: str, city: str) -> str:
        return self._theatre_service.create_theatre(theatre_name, city).id

    def create_screen_in_theatre(self, screen_name: str, theatre_id: str) -> str:
        theatre = self._theatre_service.get_theatre(theatre_id)
        return self._theatre_service.create_screen_in_theatre(screen_name, theatre).id

    def create_seat_in_screen(
        self, row_no: int, seat_no: int, category: SeatCategory, screen_id: str
    ) -> str:
        screen = self._theatre_service.get_screen(screen_id)
        return self._theatre_service.create_seat_in_screen(row_no, seat_no, category, screen).id

    def get_theatres_by_city(self, city: str) -> list[Theatre]:
        return self._theatre_service.get_theatres_by_city(city)


class ShowController:
    def __init__(
        self,
        seat_availability_service: SeatAvailabilityService,
        show_service: ShowService,
        theatre_service: TheatreService,
        movie_service: MovieService,
    ) -> None:
        self._seat_availability_service = seat_availability_service
        self._show_service = show_service
        self._theatre_service = theatre_service
        self._movie_service = movie_service

    def create_show(
        self, movie_id: str, screen_id: str, start_time: datetime, duration_in_seconds: int
    ) -> str:
        movie = self._movie_service.get_movie(movie_id)
        screen = self._theatre_service.get_screen(screen_id)
        return self._show_service.create_show(movie, screen, start_time, duration_in_seconds).id

    def get_available_seats(self, show_id: str) -> list[str]:
        show = self._show_service.get_show(show_id)
        return [seat.id for seat in self._seat_availability_service.get_available_seats(show)]

    def get_shows_for_movie_in_city(self, movie_id: str, city: str) -> list[Show]:
        return self._show_service.get_shows_for_movie_in_city(movie_id, city)


class BookingController:
    def __init__(
        self,
        show_service: ShowService,
        booking_service: BookingService,
        theatre_service: TheatreService,
    ) -> None:
        self._show_service = show_service
        self._booking_service = booking_service
        self._theatre_service = theatre_service

    def create_booking(self, user_id: str, show_id: str, seat_ids: list[str]) -> str:
        show = self._show_service.get_show(show_id)
        seats = [self._theatre_service.get_seat(seat_id) for seat_id in seat_ids]
        return self._booking_service.create_booking(user_id, show, seats).id

    def get_booking(self, booking_id: str) -> Booking:
        return self._booking_service.get_booking(booking_id)

    def cancel_booking(self, booking_id: str, user_id: str) -> None:
        self._booking_service.cancel_booking(booking_id, user_id)


class PaymentsController:
    def __init__(
        self, payments_service: PaymentsService, booking_service: BookingService
    ) -> None:
        self._payments_service = payments_service
        self._booking_service = booking_service

    def payment_success(self, booking_id: str, user_id: str) -> None:
        booking = self._booking_service.get_booking(booking_id)
        self._payments_service.process_payment_success(booking, user_id)

    def payment_failed(self, booking_id: str, user_id: str) -> None:
        booking = self._booking_service.get_booking(booking_id)
        self._payments_service.process_payment_failed(booking, user_id)
