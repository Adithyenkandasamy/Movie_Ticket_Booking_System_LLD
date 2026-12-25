import uuid
from datetime import datetime, timezone

from bookmyshow_python.enums.BookingStatus import BookingStatus
from bookmyshow_python.enums.SeatStatus import SeatStatus
from bookmyshow_python.exceptions.InvalidBookingStateException import (
    InvalidBookingStateException,
)
from bookmyshow_python.exceptions.SeatUnavailableException import SeatUnavailableException
from bookmyshow_python.models.Booking import Booking
from bookmyshow_python.models.Seat import Seat
from bookmyshow_python.models.Show import Show
from bookmyshow_python.models.ShowSeat import ShowSeat
from bookmyshow_python.models.User import User
from bookmyshow_python.providers.SeatLockProvider import SeatLockProvider
from bookmyshow_python.services.PaymentService import PaymentService
from bookmyshow_python.strategies.PricingStrategy import PricingStrategy


class BookingService:
    def __init__(
        self,
        seat_lock_provider: SeatLockProvider,
        pricing_strategy: PricingStrategy,
        payment_service: PaymentService,
    ) -> None:
        self._seat_lock_provider = seat_lock_provider
        self._pricing_strategy = pricing_strategy
        self._payment_service = payment_service

    def create_booking(self, user: User, show: Show, show_seats: list[ShowSeat]) -> Booking:
        # Step 1: Ensure seats are not permanently booked
        for show_seat in show_seats:
            if show_seat.status == SeatStatus.BOOKED:
                raise SeatUnavailableException(
                    f"Seat {show_seat.seat.id} is already booked."
                )

        # Step 2: Extract physical seats and acquire dynamic lock
        physical_seats: list[Seat] = [ss.seat for ss in show_seats]
        self._seat_lock_provider.lock_seats(show, physical_seats, user)

        # Step 3: Calculate dynamic pricing via strategy
        total_amount = self._pricing_strategy.calculate_price(show_seats)

        # Step 4: Construct pending booking
        return Booking(
            id=str(uuid.uuid4()),
            user=user,
            show=show,
            seats=show_seats,
            total_amount=total_amount,
            status=BookingStatus.PENDING,
            created_at=datetime.now(timezone.utc),
        )

    def confirm_payment_and_booking(self, booking: Booking, user: User) -> Booking:
        if booking.status != BookingStatus.PENDING:
            raise InvalidBookingStateException(
                "Cannot pay for a booking that is not PENDING."
            )

        # Step 1: Validate lock retention
        for show_seat in booking.seats:
            if not self._seat_lock_provider.validate_lock(
                booking.show, show_seat.seat, user
            ):
                booking.status = BookingStatus.EXPIRED
                raise SeatUnavailableException(
                    f"Lock expired for seat {show_seat.seat.id}. Please retry."
                )

        # Step 2: Process payment
        payment_success = self._payment_service.process_payment(booking)

        # Step 3: Mutate states based on outcome
        physical_seats = [ss.seat for ss in booking.seats]
        if payment_success:
            booking.status = BookingStatus.CONFIRMED
            for show_seat in booking.seats:
                show_seat.status = SeatStatus.BOOKED
            self._seat_lock_provider.unlock_seats(booking.show, physical_seats, user)
        else:
            booking.status = BookingStatus.CANCELLED
            self._seat_lock_provider.unlock_seats(booking.show, physical_seats, user)

        return booking
