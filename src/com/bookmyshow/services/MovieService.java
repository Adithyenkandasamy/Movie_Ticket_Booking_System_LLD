package com.bookmyshow.services;

import com.bookmyshow.exceptions.NotFoundException;
import com.bookmyshow.models.Movie;

import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;

public class MovieService {
    private final Map<String, Movie> movies = new ConcurrentHashMap<>();

    public Movie createMovie(String movieName, int durationInMinutes) {
        String id = UUID.randomUUID().toString();
        Movie movie = new Movie(id, movieName, durationInMinutes);
        movies.put(id, movie);
        return movie;
    }

    public Movie getMovie(String movieId) {
        Movie movie = movies.get(movieId);
        if (movie == null) {
            throw new NotFoundException("Movie not found with id: " + movieId);
        }
        return movie;
    }

    public List<Movie> searchMoviesByName(String query) {
        String normalized = query.toLowerCase();
        return movies.values().stream()
                .filter(m -> m.getName().toLowerCase().contains(normalized))
                .toList();
    }
}
