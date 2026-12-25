"""Seat lock provider interface and thread-safe in-memory implementation."""

from __future__ import annotations

import threading
from abc import ABC, abstractmethod
from datetime import datetime, timezone

from bookmyshow_python.exceptions import SeatUnavailableException
from bookmyshow_python.models import Seat, SeatLock, Show, User


class SeatLockProvider(ABC):
    @abstractmethod
    def lock_seats(self, show: Show, seats: list[Seat], user: User) -> None:
        pass

    @abstractmethod
    def unlock_seats(self, show: Show, seats: list[Seat], user: User) -> None:
        pass

    @abstractmethod
    def validate_lock(self, show: Show, seat: Seat, user: User) -> bool:
        pass


class InMemorySeatLockProvider(SeatLockProvider):
    def __init__(self, lock_timeout_in_seconds: int) -> None:
        self._lock_timeout_in_seconds = lock_timeout_in_seconds
        self._locks: dict[str, dict[str, SeatLock]] = {}
        self._show_monitors: dict[str, threading.RLock] = {}
        self._monitors_guard = threading.Lock()

    def _get_show_monitor(self, show_id: str) -> threading.RLock:
        with self._monitors_guard:
            if show_id not in self._show_monitors:
                self._show_monitors[show_id] = threading.RLock()
            return self._show_monitors[show_id]

    def lock_seats(self, show: Show, seats: list[Seat], user: User) -> None:
        with self._get_show_monitor(show.id):
            show_locks = self._locks.setdefault(show.id, {})

            # Step 1: Pre-validation - check if any seat is already locked and valid
            for seat in seats:
                if self._is_seat_locked(show_locks, seat, user):
                    raise SeatUnavailableException(
                        f"Seat {seat.id} is temporarily locked by another user."
                    )

            # Step 2: Atomic lock acquisition
            now = datetime.now(timezone.utc)
            for seat in seats:
                lock = SeatLock(
                    seat_id=seat.id,
                    show_id=show.id,
                    locked_by_user_id=user.id,
                    lock_time=now,
                    timeout_in_seconds=self._lock_timeout_in_seconds,
                )
                show_locks[seat.id] = lock

    def unlock_seats(self, show: Show, seats: list[Seat], user: User) -> None:
        with self._get_show_monitor(show.id):
            show_locks = self._locks.get(show.id)
            if not show_locks:
                return
            for seat in seats:
                existing_lock = show_locks.get(seat.id)
                if existing_lock is not None and existing_lock.locked_by_user_id == user.id:
                    show_locks.pop(seat.id, None)

    def validate_lock(self, show: Show, seat: Seat, user: User) -> bool:
        with self._get_show_monitor(show.id):
            show_locks = self._locks.get(show.id)
            if not show_locks:
                return False
            lock = show_locks.get(seat.id)
            return (
                lock is not None
                and not lock.is_expired()
                and lock.locked_by_user_id == user.id
            )

    @staticmethod
    def _is_seat_locked(
        show_locks: dict[str, SeatLock], seat: Seat, requesting_user: User
    ) -> bool:
        lock = show_locks.get(seat.id)
        if lock is None:
            return False
        if lock.is_expired():
            show_locks.pop(seat.id, None)
            return False
        return lock.locked_by_user_id != requesting_user.id
