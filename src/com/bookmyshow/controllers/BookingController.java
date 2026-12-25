package com.bookmyshow.controllers;

import com.bookmyshow.models.Booking;
import com.bookmyshow.models.Seat;
import com.bookmyshow.models.Show;
import com.bookmyshow.services.BookingService;
import com.bookmyshow.services.ShowService;
import com.bookmyshow.services.TheatreService;

import java.util.List;

public class BookingController {
    private final ShowService showService;
    private final BookingService bookingService;
    private final TheatreService theatreService;

    public BookingController(
            ShowService showService,
            BookingService bookingService,
            TheatreService theatreService) {
        this.showService = showService;
        this.bookingService = bookingService;
        this.theatreService = theatreService;
    }

    public String createBooking(String userId, String showId, List<String> seatIds) {
        Show show = showService.getShow(showId);
        List<Seat> seats = seatIds.stream()
                .map(theatreService::getSeat)
                .toList();
        return bookingService.createBooking(userId, show, seats).getId();
    }

    public Booking getBooking(String bookingId) {
        return bookingService.getBooking(bookingId);
    }

    public void cancelBooking(String bookingId, String userId) {
        bookingService.cancelBooking(bookingId, userId);
    }
}
