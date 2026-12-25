import time

from bookmyshow_python.enums.SeatStatus import SeatStatus
from bookmyshow_python.enums.SeatType import SeatType
from bookmyshow_python.exceptions.SeatUnavailableException import SeatUnavailableException
from bookmyshow_python.models.Cinema import Cinema
from bookmyshow_python.models.Movie import Movie
from bookmyshow_python.models.Screen import Screen
from bookmyshow_python.models.Seat import Seat
from bookmyshow_python.models.Show import Show
from bookmyshow_python.models.ShowSeat import ShowSeat
from bookmyshow_python.models.User import User
from bookmyshow_python.providers.InMemorySeatLockProvider import InMemorySeatLockProvider
from bookmyshow_python.services.BookingService import BookingService
from bookmyshow_python.services.PaymentService import PaymentService
from bookmyshow_python.strategies.DefaultPricingStrategy import DefaultPricingStrategy
from bookmyshow_python.strategies.WeekendPricingStrategy import WeekendPricingStrategy


def main() -> None:
    # 1. Setup Users, Movie, Cinema, Screen, Seats, and Show
    alice = User("U101", "Alice", "alice@example.com")
    bob = User("U102", "Bob", "bob@example.com")

    movie = Movie("M1", "Inception", 148)

    seat1 = Seat("S1", 1, 1, SeatType.REGULAR)
    seat2 = Seat("S2", 1, 2, SeatType.VIP)
    seat3 = Seat("S3", 1, 3, SeatType.REGULAR)

    screen = Screen("SCR1", "Screen 1", [seat1, seat2, seat3])
    _cinema = Cinema("C1", "PVR IMAX", "Noida", [screen])

    now_ms = int(time.time() * 1000)
    show = Show("SHOW100", movie, screen, now_ms, now_ms + 9_000_000)

    # Map physical seats to show seats
    show_seat1 = ShowSeat("SS1", show.id, seat1, SeatStatus.AVAILABLE, 200.0)
    show_seat2 = ShowSeat("SS2", show.id, seat2, SeatStatus.AVAILABLE, 400.0)
    show_seat3 = ShowSeat("SS3", show.id, seat3, SeatStatus.AVAILABLE, 200.0)

    # System Providers & Services setup
    lock_provider = InMemorySeatLockProvider(300)  # 5-minute lock TTL
    pricing_strategy = DefaultPricingStrategy()
    payment_service = PaymentService()
    booking_service = BookingService(lock_provider, pricing_strategy, payment_service)

    # ----------------------------------------------------
    # 2. SCENARIO 1: ALICE SUCCESSFULLY BOOKS SEATS SS1 & SS2
    # ----------------------------------------------------
    print("--- SCENARIO 1: Alice creates a booking ---")
    alice_booking = booking_service.create_booking(alice, show, [show_seat1, show_seat2])
    print("Booking Created for Alice!")
    print(f"Booking ID     : {alice_booking.id}")
    print(f"Total Amount   : ${alice_booking.total_amount}")
    print(f"Booking Status : {alice_booking.status.value}")
    print()

    print("--- Alice completes payment ---")
    booking_service.confirm_payment_and_booking(alice_booking, alice)
    print("Payment Successful!")
    print(f"Booking Status : {alice_booking.status.value}")
    print(f"Seat 1 Status  : {show_seat1.status.value}")
    print(f"Seat 2 Status  : {show_seat2.status.value}")
    print()

    # ----------------------------------------------------
    # 3. SCENARIO 2: BOB TRIES TO BOOK THE ALREADY BOOKED SEAT SS1
    # ----------------------------------------------------
    print("--- SCENARIO 2: Bob attempts to book already booked seat (SS1) ---")
    try:
        booking_service.create_booking(bob, show, [show_seat1, show_seat3])
    except SeatUnavailableException as exc:
        print(f"Expected Failure: {exc}")
    print()

    # ----------------------------------------------------
    # 4. SCENARIO 3: BOB SUCCESSFULLY BOOKS REMAINING SEAT SS3
    # ----------------------------------------------------
    print("--- SCENARIO 3: Bob books available seat (SS3) ---")
    bob_booking = booking_service.create_booking(bob, show, [show_seat3])
    print("Booking Created for Bob!")
    print(f"Total Amount   : ${bob_booking.total_amount}")

    booking_service.confirm_payment_and_booking(bob_booking, bob)
    print("Bob's Booking Confirmed!")
    print(f"Seat 3 Status  : {show_seat3.status.value}")
    print()

    # ----------------------------------------------------
    # 5. SCENARIO 4: DEMONSTRATING OPEN/CLOSED PRINCIPLE (SURGE PRICING)
    # ----------------------------------------------------
    print("--- SCENARIO 4: Applying Weekend Surge Pricing (1.5x) ---")
    surge_pricing = WeekendPricingStrategy(1.5)
    surge_booking_service = BookingService(lock_provider, surge_pricing, payment_service)

    seat4 = Seat("S4", 2, 1, SeatType.VIP)
    show_seat4 = ShowSeat("SS4", show.id, seat4, SeatStatus.AVAILABLE, 400.0)

    surge_booking = surge_booking_service.create_booking(alice, show, [show_seat4])
    print("Base Seat Price       : $400.0")
    print(f"Calculated Price (1.5x): ${surge_booking.total_amount}")


if __name__ == "__main__":
    main()
