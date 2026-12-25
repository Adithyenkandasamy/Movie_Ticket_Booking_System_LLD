package com.bookmyshow.models;

import com.bookmyshow.exceptions.InvalidStateException;

import java.util.Collections;
import java.util.List;
import java.util.Objects;

public class Booking {
    private final String id;
    private final Show show;
    private final List<Seat> seatsBooked;
    private final String userId;
    private final double totalAmount;
    private volatile BookingStatus bookingStatus;

    public Booking(String id, Show show, String userId, List<Seat> seatsBooked) {
        this.id = Objects.requireNonNull(id, "Booking id cannot be null");
        this.show = Objects.requireNonNull(show, "Show cannot be null");
        this.userId = Objects.requireNonNull(userId, "User id cannot be null");
        this.seatsBooked = List.copyOf(Objects.requireNonNull(seatsBooked, "Seats cannot be null"));
        this.totalAmount = seatsBooked.stream()
                .mapToDouble(seat -> seat.getSeatCategory().getPrice())
                .sum();
        this.bookingStatus = BookingStatus.CREATED;
    }

    public String getId() { return id; }
    public Show getShow() { return show; }
    public List<Seat> getSeatsBooked() { return Collections.unmodifiableList(seatsBooked); }
    public String getUserId() { return userId; }
    public double getTotalAmount() { return totalAmount; }
    public BookingStatus getBookingStatus() { return bookingStatus; }

    public boolean isConfirmed() {
        return bookingStatus == BookingStatus.CONFIRMED;
    }

    public synchronized void confirmBooking() {
        if (bookingStatus != BookingStatus.CREATED) {
            throw new InvalidStateException("Cannot confirm booking in state: " + bookingStatus);
        }
        this.bookingStatus = BookingStatus.CONFIRMED;
    }

    public synchronized void expireBooking() {
        if (bookingStatus != BookingStatus.CREATED) {
            throw new InvalidStateException("Cannot expire booking in state: " + bookingStatus);
        }
        this.bookingStatus = BookingStatus.EXPIRED;
    }

    public synchronized void cancelBooking() {
        if (bookingStatus == BookingStatus.EXPIRED || bookingStatus == BookingStatus.CANCELLED) {
            throw new InvalidStateException("Cannot cancel booking in state: " + bookingStatus);
        }
        this.bookingStatus = BookingStatus.CANCELLED;
    }

    @Override
    public String toString() {
        return String.format("Booking{id='%s', show='%s', user='%s', seats=%d, amount=%.2f, status=%s}",
                id, show.getId(), userId, seatsBooked.size(), totalAmount, bookingStatus);
    }
}
