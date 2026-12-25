"""Unit and concurrency tests for BookMyShow LLD."""

from __future__ import annotations

import threading
import time
import unittest
from concurrent.futures import ThreadPoolExecutor

from bookmyshow_python.enums import BookingStatus, SeatStatus, SeatType
from bookmyshow_python.exceptions import InvalidBookingStateException, SeatUnavailableException
from bookmyshow_python.models import Cinema, Movie, Screen, Seat, Show, ShowSeat, User
from bookmyshow_python.providers import InMemorySeatLockProvider
from bookmyshow_python.services import BookingService, PaymentService
from bookmyshow_python.strategies import DefaultPricingStrategy, WeekendPricingStrategy


class BookMyShowTest(unittest.TestCase):
    def setUp(self) -> None:
        self.alice = User("U1", "Alice", "alice@example.com")
        self.bob = User("U2", "Bob", "bob@example.com")
        self.movie = Movie("M1", "Inception", 148)
        self.seat1 = Seat("S1", 1, 1, SeatType.REGULAR)
        self.seat2 = Seat("S2", 1, 2, SeatType.VIP)
        self.seat3 = Seat("S3", 1, 3, SeatType.REGULAR)
        self.screen = Screen("SCR1", "Screen 1", [self.seat1, self.seat2, self.seat3])
        self.cinema = Cinema("C1", "PVR IMAX", "Noida", [self.screen])
        self.show = Show("SHOW1", self.movie, self.screen, 1000, 10000)

        self.ss1 = ShowSeat("SS1", self.show.id, self.seat1, SeatStatus.AVAILABLE, 200.0)
        self.ss2 = ShowSeat("SS2", self.show.id, self.seat2, SeatStatus.AVAILABLE, 400.0)
        self.ss3 = ShowSeat("SS3", self.show.id, self.seat3, SeatStatus.AVAILABLE, 200.0)

        self.lock_provider = InMemorySeatLockProvider(300)
        self.payment_service = PaymentService()
        self.booking_service = BookingService(
            self.lock_provider, DefaultPricingStrategy(), self.payment_service
        )

    def test_booking_and_payment_confirmation(self) -> None:
        booking = self.booking_service.create_booking(
            self.alice, self.show, [self.ss1, self.ss2]
        )
        self.assertEqual(booking.status, BookingStatus.PENDING)
        self.assertEqual(booking.total_amount, 600.0)

        confirmed = self.booking_service.confirm_payment_and_booking(booking, self.alice)
        self.assertEqual(confirmed.status, BookingStatus.CONFIRMED)
        self.assertEqual(self.ss1.status, SeatStatus.BOOKED)
        self.assertEqual(self.ss2.status, SeatStatus.BOOKED)

        with self.assertRaises(SeatUnavailableException):
            self.booking_service.create_booking(self.bob, self.show, [self.ss1])

    def test_weekend_pricing_strategy(self) -> None:
        surge_service = BookingService(
            self.lock_provider, WeekendPricingStrategy(1.5), self.payment_service
        )
        booking = surge_service.create_booking(self.alice, self.show, [self.ss2])
        self.assertEqual(booking.total_amount, 600.0)

    def test_concurrent_overlapping_booking(self) -> None:
        barrier = threading.Barrier(2)

        def book(user: User, seats: list[ShowSeat]) -> str:
            barrier.wait()
            try:
                self.booking_service.create_booking(user, self.show, seats)
                return "SUCCESS"
            except SeatUnavailableException:
                return "LOCKED"

        with ThreadPoolExecutor(max_workers=2) as pool:
            f1 = pool.submit(book, self.alice, [self.ss1, self.ss2])
            f2 = pool.submit(book, self.bob, [self.ss2, self.ss3])
            results = sorted([f1.result(), f2.result()])

        self.assertEqual(results, ["LOCKED", "SUCCESS"])

    def test_lock_expiration_on_confirm(self) -> None:
        short_lock_provider = InMemorySeatLockProvider(1)
        svc = BookingService(
            short_lock_provider, DefaultPricingStrategy(), self.payment_service
        )
        booking = svc.create_booking(self.alice, self.show, [self.ss1])
        time.sleep(1.1)

        with self.assertRaises(SeatUnavailableException):
            svc.confirm_payment_and_booking(booking, self.alice)
        self.assertEqual(booking.status, BookingStatus.EXPIRED)

    def test_confirm_non_pending_booking_raises(self) -> None:
        booking = self.booking_service.create_booking(self.alice, self.show, [self.ss1])
        self.booking_service.confirm_payment_and_booking(booking, self.alice)
        with self.assertRaises(InvalidBookingStateException):
            self.booking_service.confirm_payment_and_booking(booking, self.alice)


if __name__ == "__main__":
    unittest.main()
