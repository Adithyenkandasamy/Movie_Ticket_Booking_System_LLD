"""Domain exceptions for the Movie Booking System."""


class EntityNotFoundError(Exception):
    pass


class SeatUnavailableError(Exception):
    pass


class SeatLockExpiredError(Exception):
    pass


class InvalidBookingStateError(Exception):
    pass


class PaymentFailedError(Exception):
    pass
