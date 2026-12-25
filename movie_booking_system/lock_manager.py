"""Thread-safe seat lock manager with TTL expiration."""

from __future__ import annotations

import threading
from datetime import datetime, timezone

from movie_booking_system.exceptions import SeatLockExpiredError, SeatUnavailableError
from movie_booking_system.models import SeatLock, SeatState, Show, ShowSeat, User


class LockManager:
    def __init__(self, timeout_seconds: int = 600) -> None:
        if timeout_seconds <= 0:
            raise ValueError("timeout_seconds must be > 0")
        self._timeout_seconds = timeout_seconds
        self._show_locks: dict[str, dict[str, SeatLock]] = {}
        self._show_mutexes: dict[str, threading.RLock] = {}
        self._global_mutex = threading.Lock()

    def _get_mutex(self, show_id: str) -> threading.RLock:
        with self._global_mutex:
            if show_id not in self._show_mutexes:
                self._show_mutexes[show_id] = threading.RLock()
            return self._show_mutexes[show_id]

    def _purge_expired_locks(self, show: Show) -> None:
        locks = self._show_locks.get(show.show_id)
        if not locks:
            return
        expired_keys = [seat_id for seat_id, lock in locks.items() if lock.is_expired()]
        for seat_id in expired_keys:
            locks.pop(seat_id, None)
            show_seat = show.show_seats.get(seat_id)
            if show_seat is not None and show_seat.seat_state == SeatState.LOCKED:
                show_seat.seat_state = SeatState.FREE

    def lock_seats(self, show: Show, show_seats: list[ShowSeat], user: User) -> SeatLock:
        if not show_seats:
            raise ValueError("At least one seat must be provided")

        with self._get_mutex(show.show_id):
            self._purge_expired_locks(show)
            locks = self._show_locks.setdefault(show.show_id, {})

            # All-or-nothing availability check
            for ss in show_seats:
                if ss.seat_state == SeatState.RESERVED:
                    raise SeatUnavailableError(
                        f"Seat {ss.seat.seat_id} is already reserved for show {show.show_id}"
                    )
                if ss.seat.seat_id in locks:
                    raise SeatUnavailableError(
                        f"Seat {ss.seat.seat_id} is temporarily locked for show {show.show_id}"
                    )

            now = datetime.now(timezone.utc)
            seat_lock = SeatLock(
                show_id=show.show_id,
                seats=tuple(show_seats),
                locked_by=user,
                lock_time=now,
                timeout_seconds=self._timeout_seconds,
            )
            for ss in show_seats:
                ss.seat_state = SeatState.LOCKED
                locks[ss.seat.seat_id] = seat_lock
            return seat_lock

    def confirm_seats(self, show: Show, show_seats: list[ShowSeat], user: User) -> None:
        with self._get_mutex(show.show_id):
            self._purge_expired_locks(show)
            locks = self._show_locks.get(show.show_id, {})

            for ss in show_seats:
                lock = locks.get(ss.seat.seat_id)
                if lock is None or lock.locked_by != user:
                    raise SeatLockExpiredError(
                        f"Lock expired or not owned by {user.user_id} for seat {ss.seat.seat_id}"
                    )

            for ss in show_seats:
                ss.seat_state = SeatState.RESERVED
                locks.pop(ss.seat.seat_id, None)

    def unlock_seats(self, show: Show, show_seats: list[ShowSeat], user: User) -> None:
        with self._get_mutex(show.show_id):
            locks = self._show_locks.get(show.show_id)
            if not locks:
                return
            for ss in show_seats:
                lock = locks.get(ss.seat.seat_id)
                if lock is not None and lock.locked_by == user:
                    locks.pop(ss.seat.seat_id, None)
                    if ss.seat_state == SeatState.LOCKED:
                        ss.seat_state = SeatState.FREE

    def release_reserved_seats(self, show: Show, show_seats: list[ShowSeat]) -> None:
        with self._get_mutex(show.show_id):
            locks = self._show_locks.get(show.show_id, {})
            for ss in show_seats:
                locks.pop(ss.seat.seat_id, None)
                ss.seat_state = SeatState.FREE

    def get_available_seats(self, show: Show) -> list[ShowSeat]:
        with self._get_mutex(show.show_id):
            self._purge_expired_locks(show)
            return [
                ss for ss in show.show_seats.values() if ss.seat_state == SeatState.FREE
            ]
