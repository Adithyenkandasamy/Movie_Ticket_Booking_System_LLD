package com.bookmyshow.providers;

import com.bookmyshow.models.Seat;
import com.bookmyshow.models.Show;

import java.util.List;

public interface SeatLockProvider {
    void lockSeats(Show show, List<Seat> seats, String userId);
    void unlockSeats(Show show, List<Seat> seats, String userId);
    boolean validateLock(Show show, Seat seat, String userId);
    List<Seat> getLockedSeats(Show show);
}
