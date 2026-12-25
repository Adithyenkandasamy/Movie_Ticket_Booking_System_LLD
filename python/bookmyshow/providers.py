"""Seat lock provider interface and thread-safe in-memory implementation."""

from __future__ import annotations

import threading
from abc import ABC, abstractmethod
from datetime import datetime, timezone

from bookmyshow.exceptions import SeatTemporarilyUnavailableException
from bookmyshow.models import Seat, SeatLock, Show


class SeatLockProvider(ABC):
    @abstractmethod
    def lock_seats(self, show: Show, seats: list[Seat], user_id: str) -> None:
        pass

    @abstractmethod
    def unlock_seats(self, show: Show, seats: list[Seat], user_id: str) -> None:
        pass

    @abstractmethod
    def validate_lock(self, show: Show, seat: Seat, user_id: str) -> bool:
        pass

    @abstractmethod
    def get_locked_seats(self, show: Show) -> list[Seat]:
        pass


class InMemorySeatLockProvider(SeatLockProvider):
    def __init__(self, lock_timeout_in_seconds: int = 600) -> None:
        if lock_timeout_in_seconds <= 0:
            raise ValueError("Lock timeout must be > 0")
        self._lock_timeout_in_seconds = lock_timeout_in_seconds
        self._locks: dict[str, dict[Seat, SeatLock]] = {}
        self._show_mutexes: dict[str, threading.RLock] = {}
        self._global_mutex = threading.Lock()

    def _get_show_mutex(self, show_id: str) -> threading.RLock:
        with self._global_mutex:
            if show_id not in self._show_mutexes:
                self._show_mutexes[show_id] = threading.RLock()
            return self._show_mutexes[show_id]

    def lock_seats(self, show: Show, seats: list[Seat], user_id: str) -> None:
        mutex = self._get_show_mutex(show.id)
        with mutex:
            show_locks = self._locks.setdefault(show.id, {})

            # 1. All-or-nothing check before acquiring any lock
            for seat in seats:
                existing = show_locks.get(seat)
                if existing is not None and not existing.is_lock_expired():
                    raise SeatTemporarilyUnavailableException(
                        f"Seat {seat.id} is temporarily locked for show {show.id}"
                    )

            # 2. Acquire locks for all requested seats
            now = datetime.now(timezone.utc)
            for seat in seats:
                show_locks[seat] = SeatLock(
                    seat=seat,
                    show=show,
                    timeout_in_seconds=self._lock_timeout_in_seconds,
                    lock_time=now,
                    locked_by=user_id,
                )

    def unlock_seats(self, show: Show, seats: list[Seat], user_id: str) -> None:
        mutex = self._get_show_mutex(show.id)
        with mutex:
            show_locks = self._locks.get(show.id)
            if not show_locks:
                return
            for seat in seats:
                lock = show_locks.get(seat)
                if lock is not None and lock.locked_by == user_id:
                    del show_locks[seat]

    def validate_lock(self, show: Show, seat: Seat, user_id: str) -> bool:
        mutex = self._get_show_mutex(show.id)
        with mutex:
            show_locks = self._locks.get(show.id)
            if not show_locks:
                return False
            lock = show_locks.get(seat)
            if lock is None:
                return False
            if lock.is_lock_expired():
                del show_locks[seat]
                return False
            return lock.locked_by == user_id

    def get_locked_seats(self, show: Show) -> list[Seat]:
        mutex = self._get_show_mutex(show.id)
        with mutex:
            show_locks = self._locks.get(show.id)
            if not show_locks:
                return []
            expired = [seat for seat, lock in show_locks.items() if lock.is_lock_expired()]
            for seat in expired:
                del show_locks[seat]
            return list(show_locks.keys())
