# Movie Booking System (LLD)

Low-Level Design (LLD) implementation of a **Movie Booking System** in **Python 3.12**, built with thread-safe temporary seat locking, `ShowSeat` state tracking, and the Strategy Pattern for payments.

## Reference

- [L17: Movie Booking System | Low Level Design — Code-N-Code (YouTube)](https://youtu.be/1nLhwk0rDYo?si=R9Qez8RLvuw9hOrz)

## Architecture & Design

- **Models** (`movie_booking_system/models.py`):
  - Infrastructure: `Movie`, `Theatre`, `Screen`, `Seat` (`SILVER`, `GOLD`, `RECLINER`)
  - Transactional: `Show`, `ShowSeat` (`FREE`, `LOCKED`, `RESERVED`), `SeatLock`, `Booking` (`PENDING`, `CONFIRMED`, `CANCELLED`, `EXPIRED`), `PaymentDetails`
- **Concurrency & Seat Locking** (`movie_booking_system/lock_manager.py`):
  - `LockManager`: Per-show `RLock` with atomic all-or-nothing seat locking, lock ownership validation, and automatic TTL expiration.
- **Payment Strategy** (`movie_booking_system/payment.py`):
  - `PaymentStrategy` interface with `CreditCardPayment`, `UpiPayment`, and `NetbankingPayment`.
- **Services & App Facade** (`movie_booking_system/services.py`, `movie_booking_system/app.py`):
  - `CatalogService` (movies, theatres, screens, seats, shows, search by movie & city)
  - `BookingService` (initiate booking with seat lock, confirm with payment, cancel, release/expire)
  - `MovieBookingApp` facade and end-to-end demo.

## Project Structure

```text
.
├── movie_booking_system/
│   ├── __init__.py
│   ├── app.py
│   ├── exceptions.py
│   ├── lock_manager.py
│   ├── models.py
│   ├── payment.py
│   ├── services.py
│   └── tests/
│       └── test_movie_booking.py
└── README.md
```

## Run Demo & Tests

Run the demo:
```bash
python3 -m movie_booking_system.app
```

Run the test suite:
```bash
python3 -m unittest discover -s movie_booking_system/tests -v
```
