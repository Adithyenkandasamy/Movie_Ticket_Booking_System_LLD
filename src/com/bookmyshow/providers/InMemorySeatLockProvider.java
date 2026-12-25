package com.bookmyshow.providers;

import com.bookmyshow.exceptions.SeatTemporarilyUnavailableException;
import com.bookmyshow.models.Seat;
import com.bookmyshow.models.SeatLock;
import com.bookmyshow.models.Show;

import java.time.Instant;
import java.util.*;
import java.util.concurrent.ConcurrentHashMap;

public class InMemorySeatLockProvider implements SeatLockProvider {
    private final int lockTimeoutInSeconds;
    private final Map<Show, Map<Seat, SeatLock>> locks = new ConcurrentHashMap<>();

    public InMemorySeatLockProvider(int lockTimeoutInSeconds) {
        if (lockTimeoutInSeconds <= 0) {
            throw new IllegalArgumentException("Lock timeout must be > 0");
        }
        this.lockTimeoutInSeconds = lockTimeoutInSeconds;
    }

    @Override
    public void lockSeats(Show show, List<Seat> seats, String userId) {
        Map<Seat, SeatLock> showLocks = locks.computeIfAbsent(show, s -> new HashMap<>());
        synchronized (showLocks) {
            // 1. Validate all requested seats are available before locking any (all-or-nothing)
            for (Seat seat : seats) {
                SeatLock existingLock = showLocks.get(seat);
                if (existingLock != null && !existingLock.isLockExpired()) {
                    throw new SeatTemporarilyUnavailableException(
                            "Seat " + seat.getId() + " is temporarily locked for show " + show.getId());
                }
            }

            // 2. Acquire locks for all requested seats
            Instant now = Instant.now();
            for (Seat seat : seats) {
                showLocks.put(seat, new SeatLock(seat, show, lockTimeoutInSeconds, now, userId));
            }
        }
    }

    @Override
    public void unlockSeats(Show show, List<Seat> seats, String userId) {
        Map<Seat, SeatLock> showLocks = locks.get(show);
        if (showLocks == null) return;

        synchronized (showLocks) {
            for (Seat seat : seats) {
                SeatLock lock = showLocks.get(seat);
                if (lock != null && lock.getLockedBy().equals(userId)) {
                    showLocks.remove(seat);
                }
            }
        }
    }

    @Override
    public boolean validateLock(Show show, Seat seat, String userId) {
        Map<Seat, SeatLock> showLocks = locks.get(show);
        if (showLocks == null) return false;

        synchronized (showLocks) {
            SeatLock lock = showLocks.get(seat);
            if (lock == null) return false;
            if (lock.isLockExpired()) {
                showLocks.remove(seat);
                return false;
            }
            return lock.getLockedBy().equals(userId);
        }
    }

    @Override
    public List<Seat> getLockedSeats(Show show) {
        Map<Seat, SeatLock> showLocks = locks.get(show);
        if (showLocks == null) return Collections.emptyList();

        synchronized (showLocks) {
            List<Seat> activeLockedSeats = new ArrayList<>();
            Iterator<Map.Entry<Seat, SeatLock>> it = showLocks.entrySet().iterator();
            while (it.hasNext()) {
                Map.Entry<Seat, SeatLock> entry = it.next();
                if (entry.getValue().isLockExpired()) {
                    it.remove();
                } else {
                    activeLockedSeats.add(entry.getKey());
                }
            }
            return activeLockedSeats;
        }
    }
}
