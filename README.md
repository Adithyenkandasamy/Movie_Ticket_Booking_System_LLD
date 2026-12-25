# Movie Ticket Booking System (BookMyShow LLD)

Low-Level Design (LLD) implementation of a **BookMyShow-style Movie Ticket Booking System** in both **Java** and **Python**, featuring thread-safe temporary seat locking, concurrency control, payment retry handling, and a clean layered architecture.

## Reference

- [Low Level Design for BookMyShow — Shivansh Dubey (Medium)](https://dev-shivansh95.medium.com/low-level-design-for-bookmyshow-8db8465e560a)

## Architecture

- **Controllers**: `MovieController`, `TheatreController`, `ShowController`, `BookingController`, `PaymentsController`
- **Services**: `MovieService`, `TheatreService`, `ShowService`, `SeatAvailabilityService`, `BookingService`, `PaymentsService`
- **Providers**: `SeatLockProvider`, `InMemorySeatLockProvider` (atomic all-or-nothing per-show seat locking with TTL expiration)
- **Models**: `User`, `Movie`, `Theatre`, `Screen`, `Show`, `Seat`, `SeatCategory`, `SeatLock`, `Booking`, `BookingStatus`
- **Exceptions**: `NotFoundException`, `BadRequestException`, `InvalidStateException`, `SeatTemporarilyUnavailableException`, `SeatPermanentlyUnavailableException`

## Project Structure

```text
.
├── src/com/bookmyshow/     # Java 21 implementation
└── python/
    ├── bookmyshow/         # Python 3.12 implementation
    └── tests/              # Unit & concurrency tests
```

## Running the Python Implementation

Run the demo:
```bash
PYTHONPATH=python python3 -m bookmyshow.main
```

Run the test suite:
```bash
PYTHONPATH=python python3 -m unittest discover -s python/tests -v
```

## Running the Java Implementation

```bash
javac -d out $(find src -name "*.java")
java -cp out com.bookmyshow.Main
```
