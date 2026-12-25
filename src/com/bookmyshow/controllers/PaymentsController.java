package com.bookmyshow.controllers;

import com.bookmyshow.models.Booking;
import com.bookmyshow.services.BookingService;
import com.bookmyshow.services.PaymentsService;

public class PaymentsController {
    private final PaymentsService paymentsService;
    private final BookingService bookingService;

    public PaymentsController(PaymentsService paymentsService, BookingService bookingService) {
        this.paymentsService = paymentsService;
        this.bookingService = bookingService;
    }

    public void paymentSuccess(String bookingId, String userId) {
        Booking booking = bookingService.getBooking(bookingId);
        paymentsService.processPaymentSuccess(booking, userId);
    }

    public void paymentFailed(String bookingId, String userId) {
        Booking booking = bookingService.getBooking(bookingId);
        paymentsService.processPaymentFailed(booking, userId);
    }
}
