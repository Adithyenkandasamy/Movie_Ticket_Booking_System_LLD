package com.bookmyshow;

import com.bookmyshow.controllers.*;
import com.bookmyshow.exceptions.SeatPermanentlyUnavailableException;
import com.bookmyshow.exceptions.SeatTemporarilyUnavailableException;
import com.bookmyshow.models.Booking;
import com.bookmyshow.models.SeatCategory;
import com.bookmyshow.models.User;
import com.bookmyshow.providers.InMemorySeatLockProvider;
import com.bookmyshow.providers.SeatLockProvider;
import com.bookmyshow.services.*;

import java.time.Instant;
import java.time.temporal.ChronoUnit;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.*;

public class Main {
    public static void main(String[] args) throws InterruptedException {
        // 1. Wire up dependencies
        SeatLockProvider seatLockProvider = new InMemorySeatLockProvider(600); // 10 min lock timeout
        MovieService movieService = new MovieService();
        TheatreService theatreService = new TheatreService();
        ShowService showService = new ShowService();
        BookingService bookingService = new BookingService(seatLockProvider);
        SeatAvailabilityService seatAvailabilityService = new SeatAvailabilityService(bookingService, seatLockProvider);
        PaymentsService paymentsService = new PaymentsService(1, seatLockProvider, bookingService);

        MovieController movieController = new MovieController(movieService);
        TheatreController theatreController = new TheatreController(theatreService);
        ShowController showController = new ShowController(seatAvailabilityService, showService, theatreService, movieService);
        BookingController bookingController = new BookingController(showService, bookingService, theatreService);
        PaymentsController paymentsController = new PaymentsController(paymentsService, bookingService);

        // 2. Setup theatre, screen, seats, movie, and show
        String theatreId = theatreController.createTheatre("PVR IMAX", "Bengaluru");
        String screenId = theatreController.createScreenInTheatre("Screen 1", theatreId);

        List<String> seatIds = new ArrayList<>();
        for (int i = 1; i <= 5; i++) {
            seatIds.add(theatreController.createSeatInScreen(1, i, SeatCategory.SILVER, screenId));
        }
        for (int i = 1; i <= 5; i++) {
            seatIds.add(theatreController.createSeatInScreen(2, i, SeatCategory.PLATINUM, screenId));
        }

        String movieId = movieController.createMovie("Interstellar", 169);
        String showId = showController.createShow(
                movieId, screenId, Instant.now().plus(2, ChronoUnit.HOURS), 169 * 60);

        System.out.println("Initial available seats: " + showController.getAvailableSeats(showId).size());

        // 3. Simulate two users concurrently trying to book overlapping seats
        User user1 = new User("u1", "Alice", "alice@example.com");
        User user2 = new User("u2", "Bob", "bob@example.com");

        List<String> user1Seats = List.of(seatIds.get(5), seatIds.get(6)); // 2 Platinum seats
        List<String> user2Seats = List.of(seatIds.get(6), seatIds.get(7)); // Overlaps on seatIds.get(6)

        ExecutorService executor = Executors.newFixedThreadPool(2);
        CountDownLatch startGate = new CountDownLatch(1);

        Callable<String> task1 = () -> {
            startGate.await();
            try {
                String bookingId = bookingController.createBooking(user1.getId(), showId, user1Seats);
                return "User1 booked: " + bookingId;
            } catch (SeatTemporarilyUnavailableException e) {
                return "User1 failed (seat locked): " + e.getMessage();
            }
        };

        Callable<String> task2 = () -> {
            startGate.await();
            try {
                String bookingId = bookingController.createBooking(user2.getId(), showId, user2Seats);
                return "User2 booked: " + bookingId;
            } catch (SeatTemporarilyUnavailableException e) {
                return "User2 failed (seat locked): " + e.getMessage();
            }
        };

        Future<String> f1 = executor.submit(task1);
        Future<String> f2 = executor.submit(task2);
        startGate.countDown();

        try {
            System.out.println(f1.get());
            System.out.println(f2.get());
        } catch (ExecutionException e) {
            e.printStackTrace();
        } finally {
            executor.shutdown();
        }

        System.out.println("Available seats while locked: " + showController.getAvailableSeats(showId).size());

        // 4. Sequential booking + payment flow
        List<String> user3Seats = List.of(seatIds.get(0), seatIds.get(1)); // 2 Silver seats
        String booking3Id = bookingController.createBooking("u3", showId, user3Seats);
        Booking booking3 = bookingController.getBooking(booking3Id);
        System.out.println("Created booking: " + booking3);

        // Simulate 1st payment failure (within retry limit = 1)
        paymentsController.paymentFailed(booking3Id, "u3");
        System.out.println("After 1st failed payment: " + bookingController.getBooking(booking3Id).getBookingStatus());

        // Retry and succeed
        paymentsController.paymentSuccess(booking3Id, "u3");
        System.out.println("After payment success: " + bookingController.getBooking(booking3Id));

        // Attempting to book permanently booked seats should fail
        try {
            bookingController.createBooking("u4", showId, List.of(seatIds.get(0)));
        } catch (SeatPermanentlyUnavailableException e) {
            System.out.println("Expected failure on already-booked seat: " + e.getMessage());
        }
    }
}
