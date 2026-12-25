"""Domain exceptions for the BookMyShow booking system."""


class NotFoundException(Exception):
    pass


class BadRequestException(Exception):
    pass


class InvalidStateException(Exception):
    pass


class SeatTemporarilyUnavailableException(Exception):
    pass


class SeatPermanentlyUnavailableException(Exception):
    pass
