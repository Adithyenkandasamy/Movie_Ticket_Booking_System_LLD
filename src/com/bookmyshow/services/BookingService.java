package com.bookmyshow.services;

import com.bookmyshow.exceptions.BadRequestException;
import com.bookmyshow.exceptions.NotFoundException;
import com.bookmyshow.exceptions.SeatPermanentlyUnavailableException;
import com.bookmyshow.models.Booking;
import com.bookmyshow.models.Seat;
import com.bookmyshow.models.Show;
import com.bookmyshow.providers.SeatLockProvider;

import java.util.*;
import java.util.concurrent.ConcurrentHashMap;

public class BookingService {
    private final Map<String, Booking> bookings = new ConcurrentHashMap<>();
    private final SeatLockProvider seatLockProvider;

    public BookingService(SeatLockProvider seatLockProvider) {
        this.seatLockProvider = Objects.requireNonNull(seatLockProvider);
    }

    public Booking createBooking(String userId, Show show, List<Seat> seats) {
        if (seats == null || seats.isEmpty()) {
            throw new BadRequestException("At least one seat must be selected");
        }

        Set<Seat> bookedSeats = new HashSet<>(getBookedSeats(show));
        for (Seat seat : seats) {
            if (bookedSeats.contains(seat)) {
                throw new SeatPermanentlyUnavailableException(
                        "Seat " + seat.getId() + " is already permanently booked for show " + show.getId());
            }
        }

        // Acquire temporary lock (throws SeatTemporarilyUnavailableException if any seat is locked)
        seatLockProvider.lockSeats(show, seats, userId);

        String bookingId = UUID.randomUUID().toString();
        Booking booking = new Booking(bookingId, show, userId, seats);
        bookings.put(bookingId, booking);
        return booking;
    }

    public Booking getBooking(String bookingId) {
        Booking booking = bookings.get(bookingId);
        if (booking == null) {
            throw new NotFoundException("Booking not found with id: " + bookingId);
        }
        return booking;
    }

    public List<Seat> getBookedSeats(Show show) {
        return bookings.values().stream()
                .filter(b -> b.getShow().equals(show))
                .filter(Booking::isConfirmed)
                .flatMap(b -> b.getSeatsBooked().stream())
                .toList();
    }

    public void confirmBooking(Booking booking, String userId) {
        if (!booking.getUserId().equals(userId)) {
            throw new BadRequestException("Booking does not belong to user: " + userId);
        }
        for (Seat seat : booking.getSeatsBooked()) {
            if (!seatLockProvider.validateLock(booking.getShow(), seat, userId)) {
                booking.expireBooking();
                throw new BadRequestException("Seat lock expired or invalid for seat: " + seat.getId());
            }
        }
        booking.confirmBooking();
        seatLockProvider.unlockSeats(booking.getShow(), booking.getSeatsBooked(), userId);
    }

    public void cancelBooking(String bookingId, String userId) {
        Booking booking = getBooking(bookingId);
        if (!booking.getUserId().equals(userId)) {
            throw new BadRequestException("Booking does not belong to user: " + userId);
        }
        booking.cancelBooking();
        seatLockProvider.unlockSeats(booking.getShow(), booking.getSeatsBooked(), userId);
    }
}
