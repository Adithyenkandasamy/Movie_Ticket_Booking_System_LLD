"""Application facade & end-to-end demo for Movie Booking System."""

from __future__ import annotations

import threading
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

from movie_booking_system.exceptions import PaymentFailedError, SeatUnavailableError
from movie_booking_system.lock_manager import LockManager
from movie_booking_system.models import SeatCategory, User
from movie_booking_system.payment import CreditCardPayment, UpiPayment
from movie_booking_system.services import BookingService, CatalogService


class MovieBookingApp:
    def __init__(self, lock_timeout_seconds: int = 600) -> None:
        self.lock_manager = LockManager(timeout_seconds=lock_timeout_seconds)
        self.catalog = CatalogService()
        self.booking_service = BookingService(self.lock_manager)


def run_demo() -> None:
    app = MovieBookingApp(lock_timeout_seconds=600)

    # 1. Setup Movie, Theatre, Screen, Seats, and Show
    movie = app.catalog.add_movie("Interstellar", 169, "Sci-Fi", "English")
    theatre = app.catalog.add_theatre("PVR IMAX", "Bengaluru")
    screen = app.catalog.add_screen(theatre, screen_number=1)

    for col in range(1, 6):
        app.catalog.add_seat(screen, row=1, column=col, category=SeatCategory.SILVER)
        app.catalog.add_seat(screen, row=2, column=col, category=SeatCategory.RECLINER)

    show = app.catalog.create_show(
        movie=movie,
        theatre=theatre,
        screen=screen,
        start_time=datetime.now(timezone.utc) + timedelta(hours=2),
    )

    shows = app.catalog.get_shows_by_movie_and_city("Interstellar", "Bengaluru")
    print(f"Found {len(shows)} show(s) for Interstellar in Bengaluru")
    print(f"Initial free seats: {len(app.booking_service.get_available_seats(show))}")

    # 2. Concurrent booking race condition test
    alice = User("u1", "Alice", "alice@example.com")
    bob = User("u2", "Bob", "bob@example.com")
    barrier = threading.Barrier(2)

    def try_book(user: User, seat_ids: list[str]) -> str:
        barrier.wait()
        try:
            booking = app.booking_service.initiate_booking(user, show, seat_ids)
            return f"{user.name} locked seats -> {booking}"
        except SeatUnavailableError as exc:
            return f"{user.name} blocked -> {exc}"

    with ThreadPoolExecutor(max_workers=2) as pool:
        f1 = pool.submit(try_book, alice, ["R2C1", "R2C2"])
        f2 = pool.submit(try_book, bob, ["R2C2", "R2C3"])
        print(f1.result())
        print(f2.result())

    print(f"Free seats while locked: {len(app.booking_service.get_available_seats(show))}")

    # 3. Payment success via Strategy Pattern (UPI)
    charlie = User("u3", "Charlie", "charlie@example.com")
    booking3 = app.booking_service.initiate_booking(charlie, show, ["R1C1", "R1C2"])
    confirmed = app.booking_service.confirm_booking(
        booking3.booking_id, charlie, UpiPayment("charlie@okicici")
    )
    print(f"Confirmed booking: {confirmed} | Payment: {confirmed.payment_details}")

    # 4. Payment failure releases locks and expires booking
    dave = User("u4", "Dave", "dave@example.com")
    booking4 = app.booking_service.initiate_booking(dave, show, ["R1C3"])
    try:
        app.booking_service.confirm_booking(
            booking4.booking_id,
            dave,
            CreditCardPayment("4242", should_succeed=False),
        )
    except PaymentFailedError as exc:
        print(f"Payment failed as expected: {exc}")
    print(f"Booking4 status: {booking4.booking_status.value}")
    print(f"Free seats after failed payment: {len(app.booking_service.get_available_seats(show))}")


if __name__ == "__main__":
    run_demo()
