package com.bookmyshow.models;

import java.time.Instant;
import java.util.Objects;

public class SeatLock {
    private final Seat seat;
    private final Show show;
    private final int timeoutInSeconds;
    private final Instant lockTime;
    private final String lockedBy;

    public SeatLock(Seat seat, Show show, int timeoutInSeconds, Instant lockTime, String lockedBy) {
        this.seat = Objects.requireNonNull(seat);
        this.show = Objects.requireNonNull(show);
        this.timeoutInSeconds = timeoutInSeconds;
        this.lockTime = Objects.requireNonNull(lockTime);
        this.lockedBy = Objects.requireNonNull(lockedBy);
    }

    public boolean isLockExpired() {
        Instant lockExpiry = lockTime.plusSeconds(timeoutInSeconds);
        return Instant.now().isAfter(lockExpiry);
    }

    public Seat getSeat() { return seat; }
    public Show getShow() { return show; }
    public int getTimeoutInSeconds() { return timeoutInSeconds; }
    public Instant getLockTime() { return lockTime; }
    public String getLockedBy() { return lockedBy; }
}
