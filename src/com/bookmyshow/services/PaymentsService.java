package com.bookmyshow.services;

import com.bookmyshow.exceptions.BadRequestException;
import com.bookmyshow.models.Booking;
import com.bookmyshow.providers.SeatLockProvider;

import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.atomic.AtomicInteger;

public class PaymentsService {
    private final Map<Booking, AtomicInteger> bookingFailures = new ConcurrentHashMap<>();
    private final int allowedRetries;
    private final SeatLockProvider seatLockProvider;
    private final BookingService bookingService;

    public PaymentsService(int allowedRetries, SeatLockProvider seatLockProvider, BookingService bookingService) {
        this.allowedRetries = allowedRetries;
        this.seatLockProvider = seatLockProvider;
        this.bookingService = bookingService;
    }

    public void processPaymentSuccess(Booking booking, String userId) {
        bookingService.confirmBooking(booking, userId);
    }

    public void processPaymentFailed(Booking booking, String userId) {
        if (!booking.getUserId().equals(userId)) {
            throw new BadRequestException("Booking does not belong to user: " + userId);
        }
        int failuresCount = bookingFailures
                .computeIfAbsent(booking, b -> new AtomicInteger(0))
                .incrementAndGet();

        if (failuresCount > allowedRetries) {
            seatLockProvider.unlockSeats(booking.getShow(), booking.getSeatsBooked(), userId);
            booking.expireBooking();
        }
    }

    public int getFailureCount(Booking booking) {
        AtomicInteger count = bookingFailures.get(booking);
        return count == null ? 0 : count.get();
    }
}
