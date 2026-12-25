from bookmyshow_python.models.Booking import Booking


class PaymentService:
    def process_payment(self, booking: Booking) -> bool:
        print(f"Payment for amount {booking.total_amount} successful.")
        return True
