"""Unit and concurrency tests for Movie Booking System."""

from __future__ import annotations

import threading
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

from movie_booking_system.app import MovieBookingApp
from movie_booking_system.exceptions import (
    PaymentFailedError,
    SeatLockExpiredError,
    SeatUnavailableError,
)
from movie_booking_system.models import BookingStatus, SeatCategory, SeatState, User
from movie_booking_system.payment import CreditCardPayment, NetbankingPayment, UpiPayment


class MovieBookingSystemTest(unittest.TestCase):
    def setUp(self) -> None:
        self.app = MovieBookingApp(lock_timeout_seconds=60)
        self.movie = self.app.catalog.add_movie("Inception", 148, "Sci-Fi", "English")
        self.theatre = self.app.catalog.add_theatre("INOX", "Mumbai")
        self.screen = self.app.catalog.add_screen(self.theatre, screen_number=1)
        for col in range(1, 6):
            self.app.catalog.add_seat(self.screen, row=1, column=col, category=SeatCategory.GOLD)
        self.show = self.app.catalog.create_show(
            self.movie,
            self.theatre,
            self.screen,
            datetime.now(timezone.utc) + timedelta(hours=3),
        )
        self.alice = User("u1", "Alice", "alice@example.com")
        self.bob = User("u2", "Bob", "bob@example.com")

    def test_booking_and_upi_payment_confirmation(self) -> None:
        booking = self.app.booking_service.initiate_booking(
            self.alice, self.show, ["R1C1", "R1C2"]
        )
        self.assertEqual(booking.booking_status, BookingStatus.PENDING)
        self.assertEqual(len(self.app.booking_service.get_available_seats(self.show)), 3)

        confirmed = self.app.booking_service.confirm_booking(
            booking.booking_id, self.alice, UpiPayment("alice@upi")
        )
        self.assertEqual(confirmed.booking_status, BookingStatus.CONFIRMED)
        self.assertEqual(confirmed.amount, 500.0)
        self.assertEqual(self.show.show_seats["R1C1"].seat_state, SeatState.RESERVED)

        with self.assertRaises(SeatUnavailableError):
            self.app.booking_service.initiate_booking(self.bob, self.show, ["R1C1"])

    def test_concurrent_overlapping_booking(self) -> None:
        barrier = threading.Barrier(2)

        def book(user: User, seats: list[str]) -> str:
            barrier.wait()
            try:
                self.app.booking_service.initiate_booking(user, self.show, seats)
                return "SUCCESS"
            except SeatUnavailableError:
                return "BLOCKED"

        with ThreadPoolExecutor(max_workers=2) as pool:
            f1 = pool.submit(book, self.alice, ["R1C1", "R1C2"])
            f2 = pool.submit(book, self.bob, ["R1C2", "R1C3"])
            results = sorted([f1.result(), f2.result()])

        self.assertEqual(results, ["BLOCKED", "SUCCESS"])

    def test_payment_failure_unlocks_seats_and_expires_booking(self) -> None:
        booking = self.app.booking_service.initiate_booking(self.alice, self.show, ["R1C1"])
        with self.assertRaises(PaymentFailedError):
            self.app.booking_service.confirm_booking(
                booking.booking_id,
                self.alice,
                CreditCardPayment("1234", should_succeed=False),
            )
        self.assertEqual(booking.booking_status, BookingStatus.EXPIRED)
        self.assertEqual(self.show.show_seats["R1C1"].seat_state, SeatState.FREE)
        self.assertEqual(len(self.app.booking_service.get_available_seats(self.show)), 5)

    def test_lock_expiration_releases_seats(self) -> None:
        short_app = MovieBookingApp(lock_timeout_seconds=1)
        movie = short_app.catalog.add_movie("Dune", 155, "Sci-Fi", "English")
        theatre = short_app.catalog.add_theatre("PVR", "Delhi")
        screen = short_app.catalog.add_screen(theatre, 1)
        short_app.catalog.add_seat(screen, 1, 1, SeatCategory.SILVER)
        show = short_app.catalog.create_show(
            movie, theatre, screen, datetime.now(timezone.utc) + timedelta(hours=1)
        )

        booking = short_app.booking_service.initiate_booking(self.alice, show, ["R1C1"])
        self.assertEqual(len(short_app.booking_service.get_available_seats(show)), 0)

        time.sleep(1.1)
        self.assertEqual(len(short_app.booking_service.get_available_seats(show)), 1)
        with self.assertRaises(SeatLockExpiredError):
            short_app.booking_service.confirm_booking(
                booking.booking_id, self.alice, NetbankingPayment("HDFC")
            )
        self.assertEqual(booking.booking_status, BookingStatus.EXPIRED)

    def test_cancel_confirmed_booking_frees_seats(self) -> None:
        booking = self.app.booking_service.initiate_booking(self.alice, self.show, ["R1C4"])
        self.app.booking_service.confirm_booking(
            booking.booking_id, self.alice, CreditCardPayment("9999")
        )
        self.assertEqual(len(self.app.booking_service.get_available_seats(self.show)), 4)

        self.app.booking_service.cancel_booking(booking.booking_id, self.alice)
        self.assertEqual(booking.booking_status, BookingStatus.CANCELLED)
        self.assertEqual(len(self.app.booking_service.get_available_seats(self.show)), 5)


if __name__ == "__main__":
    unittest.main()
