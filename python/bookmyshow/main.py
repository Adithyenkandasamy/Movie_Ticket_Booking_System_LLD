"""Demo driver for the BookMyShow Movie Ticket Booking System."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
import threading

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
from bookmyshow.models import SeatCategory, User
from bookmyshow.providers import InMemorySeatLockProvider
from bookmyshow.services import (
    BookingService,
    MovieService,
    PaymentsService,
    SeatAvailabilityService,
    ShowService,
    TheatreService,
)


def main() -> None:
    # 1. Wire up dependencies
    seat_lock_provider = InMemorySeatLockProvider(lock_timeout_in_seconds=600)
    movie_service = MovieService()
    theatre_service = TheatreService()
    show_service = ShowService()
    booking_service = BookingService(seat_lock_provider)
    seat_availability_service = SeatAvailabilityService(booking_service, seat_lock_provider)
    payments_service = PaymentsService(
        allowed_retries=1,
        seat_lock_provider=seat_lock_provider,
        booking_service=booking_service,
    )

    movie_controller = MovieController(movie_service)
    theatre_controller = TheatreController(theatre_service)
    show_controller = ShowController(
        seat_availability_service, show_service, theatre_service, movie_service
    )
    booking_controller = BookingController(show_service, booking_service, theatre_service)
    payments_controller = PaymentsController(payments_service, booking_service)

    # 2. Setup theatre, screen, seats, movie, and show
    theatre_id = theatre_controller.create_theatre("PVR IMAX", "Bengaluru")
    screen_id = theatre_controller.create_screen_in_theatre("Screen 1", theatre_id)

    seat_ids: list[str] = []
    for i in range(1, 6):
        seat_ids.append(
            theatre_controller.create_seat_in_screen(1, i, SeatCategory.SILVER, screen_id)
        )
    for i in range(1, 6):
        seat_ids.append(
            theatre_controller.create_seat_in_screen(2, i, SeatCategory.PLATINUM, screen_id)
        )

    movie_id = movie_controller.create_movie("Interstellar", 169)
    show_id = show_controller.create_show(
        movie_id,
        screen_id,
        datetime.now(timezone.utc) + timedelta(hours=2),
        169 * 60,
    )

    print(f"Initial available seats: {len(show_controller.get_available_seats(show_id))}")

    # 3. Simulate two users concurrently trying to book overlapping seats
    user1 = User("u1", "Alice", "alice@example.com")
    user2 = User("u2", "Bob", "bob@example.com")

    user1_seats = [seat_ids[5], seat_ids[6]]  # 2 Platinum seats
    user2_seats = [seat_ids[6], seat_ids[7]]  # Overlaps on seat_ids[6]

    barrier = threading.Barrier(2)

    def attempt_booking(user: User, seats: list[str]) -> str:
        barrier.wait()
        try:
            booking_id = booking_controller.create_booking(user.id, show_id, seats)
            return f"{user.name} booked: {booking_id}"
        except SeatTemporarilyUnavailableException as exc:
            return f"{user.name} failed (seat locked): {exc}"

    with ThreadPoolExecutor(max_workers=2) as executor:
        f1 = executor.submit(attempt_booking, user1, user1_seats)
        f2 = executor.submit(attempt_booking, user2, user2_seats)
        print(f1.result())
        print(f2.result())

    print(f"Available seats while locked: {len(show_controller.get_available_seats(show_id))}")

    # 4. Sequential booking + payment retry + confirmation flow
    user3_seats = [seat_ids[0], seat_ids[1]]  # 2 Silver seats
    booking3_id = booking_controller.create_booking("u3", show_id, user3_seats)
    print(f"Created booking: {booking_controller.get_booking(booking3_id)}")

    payments_controller.payment_failed(booking3_id, "u3")
    print(
        f"After 1st failed payment: {booking_controller.get_booking(booking3_id).booking_status.value}"
    )

    payments_controller.payment_success(booking3_id, "u3")
    print(f"After payment success: {booking_controller.get_booking(booking3_id)}")

    # 5. Attempting to book permanently booked seats should fail
    try:
        booking_controller.create_booking("u4", show_id, [seat_ids[0]])
    except SeatPermanentlyUnavailableException as exc:
        print(f"Expected failure on already-booked seat: {exc}")


if __name__ == "__main__":
    main()
