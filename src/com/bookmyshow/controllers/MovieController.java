package com.bookmyshow.controllers;

import com.bookmyshow.models.Movie;
import com.bookmyshow.services.MovieService;

import java.util.List;

public class MovieController {
    private final MovieService movieService;

    public MovieController(MovieService movieService) {
        this.movieService = movieService;
    }

    public String createMovie(String movieName, int durationInMinutes) {
        return movieService.createMovie(movieName, durationInMinutes).getId();
    }

    public Movie getMovie(String movieId) {
        return movieService.getMovie(movieId);
    }

    public List<Movie> searchMovies(String query) {
        return movieService.searchMoviesByName(query);
    }
}
