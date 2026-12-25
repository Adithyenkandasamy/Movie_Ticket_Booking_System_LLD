package com.bookmyshow.services;

import com.bookmyshow.models.Seat;
import com.bookmyshow.models.Show;
import com.bookmyshow.providers.SeatLockProvider;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

public class SeatAvailabilityService {
    private final BookingService bookingService;
    private final SeatLockProvider seatLockProvider;

    public SeatAvailabilityService(BookingService bookingService, SeatLockProvider seatLockProvider) {
        this.bookingService = bookingService;
        this.seatLockProvider = seatLockProvider;
    }

    public List<Seat> getAvailableSeats(Show show) {
        List<Seat> allSeats = new ArrayList<>(show.getScreen().getSeats());
        Set<Seat> unavailableSeats = new HashSet<>(getUnavailableSeats(show));
        allSeats.removeAll(unavailableSeats);
        return allSeats;
    }

    private List<Seat> getUnavailableSeats(Show show) {
        List<Seat> unavailableSeats = new ArrayList<>(bookingService.getBookedSeats(show));
        unavailableSeats.addAll(seatLockProvider.getLockedSeats(show));
        return unavailableSeats;
    }
}
