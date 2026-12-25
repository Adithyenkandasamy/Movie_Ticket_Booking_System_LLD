# BookMyShow — Movie Ticket Booking System (LLD)

Low-Level Design (LLD) implementation of **BookMyShow** in **Python 3.12**, ported directly from **Code-N-Code's LLD Masterclass**.

## References

- **GitHub Source**: [Code-N-Code/codencode-lld-masterclass — `JAVA/bookmyshow`](https://github.com/Code-N-Code/codencode-lld-masterclass/tree/main/JAVA/bookmyshow)
- **YouTube Lecture**: [L17: Movie Booking System | Low Level Design — Code-N-Code](https://youtu.be/1nLhwk0rDYo?si=R9Qez8RLvuw9hOrz)

## Architecture

- **Enums** (`bookmyshow/enums.py`): `BookingStatus`, `SeatStatus`, `SeatType`
- **Exceptions** (`bookmyshow/exceptions.py`): `InvalidBookingStateException`, `SeatUnavailableException`
- **Models** (`bookmyshow/models.py`): `User`, `Movie`, `Seat`, `Screen`, `Cinema`, `Show`, `ShowSeat`, `SeatLock`, `Booking`
- **Pricing Strategies** (`bookmyshow/strategies.py`): `PricingStrategy`, `DefaultPricingStrategy`, `WeekendPricingStrategy`
- **Seat Lock Provider** (`bookmyshow/providers.py`): `SeatLockProvider`, `InMemorySeatLockProvider` (per-show `RLock`, atomic all-or-nothing seat locking, TTL expiration)
- **Services** (`bookmyshow/services.py`): `BookingService`, `PaymentService`
- **Demo & Tests**: `bookmyshow/main.py`, `bookmyshow/tests/test_bookmyshow.py`

## Run Demo & Tests

Run the demo:
```bash
python3 -m bookmyshow.main
```

Run the test suite:
```bash
python3 -m unittest discover -s bookmyshow/tests -v
```
