package com.bookmyshow.controllers;

import com.bookmyshow.models.Movie;
import com.bookmyshow.models.Screen;
import com.bookmyshow.models.Seat;
import com.bookmyshow.models.Show;
import com.bookmyshow.services.MovieService;
import com.bookmyshow.services.SeatAvailabilityService;
import com.bookmyshow.services.ShowService;
import com.bookmyshow.services.TheatreService;

import java.time.Instant;
import java.util.List;

public class ShowController {
    private final SeatAvailabilityService seatAvailabilityService;
    private final ShowService showService;
    private final TheatreService theatreService;
    private final MovieService movieService;

    public ShowController(
            SeatAvailabilityService seatAvailabilityService,
            ShowService showService,
            TheatreService theatreService,
            MovieService movieService) {
        this.seatAvailabilityService = seatAvailabilityService;
        this.showService = showService;
        this.theatreService = theatreService;
        this.movieService = movieService;
    }

    public String createShow(String movieId, String screenId, Instant startTime, int durationInSeconds) {
        Movie movie = movieService.getMovie(movieId);
        Screen screen = theatreService.getScreen(screenId);
        return showService.createShow(movie, screen, startTime, durationInSeconds).getId();
    }

    public List<String> getAvailableSeats(String showId) {
        Show show = showService.getShow(showId);
        return seatAvailabilityService.getAvailableSeats(show).stream()
                .map(Seat::getId)
                .toList();
    }

    public List<Show> getShowsForMovieInCity(String movieId, String city) {
        return showService.getShowsForMovieInCity(movieId, city);
    }
}
