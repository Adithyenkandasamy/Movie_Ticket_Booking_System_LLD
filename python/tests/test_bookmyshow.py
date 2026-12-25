"""Unit and concurrency tests for the BookMyShow Python LLD."""

from __future__ import annotations

import threading
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

from bookmyshow.controllers import (
    BookingController,
    MovieController,
    PaymentsController,
    ShowController,
    TheatreController,
)
from bookmyshow.exceptions import (
    SeatPermanentlyUnavailableException,
    SeatTemporarilyUnavailableException,
)
from bookmyshow.models import BookingStatus, PaymentStatus, SeatCategory
from bookmyshow.providers import InMemorySeatLockProvider
from bookmyshow.services import (
    BookingService,
    MovieService,
    PaymentsService,
    SeatAvailabilityService,
    ShowService,
    TheatreService,
)


class BookMyShowTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.lock_provider = InMemorySeatLockProvider(lock_timeout_in_seconds=60)
        self.movie_service = MovieService()
        self.theatre_service = TheatreService()
        self.show_service = ShowService()
        self.booking_service = BookingService(self.lock_provider)
        self.availability_service = SeatAvailabilityService(
            self.booking_service, self.lock_provider
        )
        self.payments_service = PaymentsService(
            allowed_retries=1,
            seat_lock_provider=self.lock_provider,
            booking_service=self.booking_service,
        )

        self.movie_ctrl = MovieController(self.movie_service)
        self.theatre_ctrl = TheatreController(self.theatre_service)
        self.show_ctrl = ShowController(
            self.availability_service,
            self.show_service,
            self.theatre_service,
            self.movie_service,
        )
        self.booking_ctrl = BookingController(
            self.show_service, self.booking_service, self.theatre_service
        )
        self.payments_ctrl = PaymentsController(self.payments_service, self.booking_service)

        theatre_id = self.theatre_ctrl.create_theatre("INOX", "Mumbai")
        screen_id = self.theatre_ctrl.create_screen_in_theatre("Audi 1", theatre_id)
        self.seats = [
            self.theatre_ctrl.create_seat_in_screen(1, i, SeatCategory.GOLD, screen_id)
            for i in range(1, 6)
        ]
        self.movie_id = self.movie_ctrl.create_movie("Inception", 148)
        self.show_id = self.show_ctrl.create_show(
            self.movie_id,
            screen_id,
            datetime.now(timezone.utc) + timedelta(hours=3),
            148 * 60,
        )

    def test_booking_and_payment_confirmation_flow(self) -> None:
        self.assertEqual(len(self.show_ctrl.get_available_seats(self.show_id)), 5)

        booking_id = self.booking_ctrl.create_booking("u1", self.show_id, self.seats[:2])
        self.assertEqual(len(self.show_ctrl.get_available_seats(self.show_id)), 3)

        self.payments_ctrl.payment_success(booking_id, "u1")
        booking = self.booking_ctrl.get_booking(booking_id)
        self.assertEqual(booking.booking_status, BookingStatus.CONFIRMED)
        self.assertEqual(booking.total_amount, 500.0)
        payments = self.payments_service.get_payments_for_booking(booking_id)
        self.assertEqual(len(payments), 1)
        self.assertEqual(payments[0].status, PaymentStatus.SUCCESS)

        with self.assertRaises(SeatPermanentlyUnavailableException):
            self.booking_ctrl.create_booking("u2", self.show_id, [self.seats[0]])

    def test_concurrent_overlapping_booking_allows_only_one_user(self) -> None:
        barrier = threading.Barrier(2)

        def book(user_id: str, seat_ids: list[str]) -> str:
            barrier.wait()
            try:
                self.booking_ctrl.create_booking(user_id, self.show_id, seat_ids)
                return "SUCCESS"
            except SeatTemporarilyUnavailableException:
                return "LOCKED"

        with ThreadPoolExecutor(max_workers=2) as pool:
            f1 = pool.submit(book, "u1", [self.seats[0], self.seats[1]])
            f2 = pool.submit(book, "u2", [self.seats[1], self.seats[2]])
            results = sorted([f1.result(), f2.result()])

        self.assertEqual(results, ["LOCKED", "SUCCESS"])

    def test_payment_failure_exceeding_retries_expires_booking_and_unlocks(self) -> None:
        booking_id = self.booking_ctrl.create_booking("u1", self.show_id, [self.seats[0]])
        self.assertEqual(len(self.show_ctrl.get_available_seats(self.show_id)), 4)

        # 1st failure (allowed_retries = 1) -> still CREATED and locked
        self.payments_ctrl.payment_failed(booking_id, "u1")
        self.assertEqual(
            self.booking_ctrl.get_booking(booking_id).booking_status, BookingStatus.CREATED
        )
        self.assertEqual(len(self.show_ctrl.get_available_seats(self.show_id)), 4)

        # 2nd failure -> exceeds retries -> EXPIRED and seats unlocked
        self.payments_ctrl.payment_failed(booking_id, "u1")
        self.assertEqual(
            self.booking_ctrl.get_booking(booking_id).booking_status, BookingStatus.EXPIRED
        )
        self.assertEqual(len(self.show_ctrl.get_available_seats(self.show_id)), 5)

    def test_lock_expiration_releases_seats(self) -> None:
        short_lock_provider = InMemorySeatLockProvider(lock_timeout_in_seconds=1)
        booking_svc = BookingService(short_lock_provider)
        avail_svc = SeatAvailabilityService(booking_svc, short_lock_provider)

        show = self.show_service.get_show(self.show_id)
        seat = self.theatre_service.get_seat(self.seats[0])

        booking_svc.create_booking("u1", show, [seat])
        self.assertEqual(len(avail_svc.get_available_seats(show)), 4)

        time.sleep(1.1)
        self.assertEqual(len(avail_svc.get_available_seats(show)), 5)


if __name__ == "__main__":
    unittest.main()
