package com.bookmyshow.services;

import com.bookmyshow.exceptions.NotFoundException;
import com.bookmyshow.models.Movie;
import com.bookmyshow.models.Screen;
import com.bookmyshow.models.Show;

import java.time.Instant;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;

public class ShowService {
    private final Map<String, Show> shows = new ConcurrentHashMap<>();

    public Show createShow(Movie movie, Screen screen, Instant startTime, int durationInSeconds) {
        String id = UUID.randomUUID().toString();
        Show show = new Show(id, movie, screen, startTime, durationInSeconds);
        shows.put(id, show);
        return show;
    }

    public Show getShow(String showId) {
        Show show = shows.get(showId);
        if (show == null) {
            throw new NotFoundException("Show not found with id: " + showId);
        }
        return show;
    }

    public List<Show> getShowsForScreen(Screen screen) {
        return shows.values().stream()
                .filter(s -> s.getScreen().getId().equals(screen.getId()))
                .toList();
    }

    public List<Show> getShowsForMovieInCity(String movieId, String city) {
        return shows.values().stream()
                .filter(s -> s.getMovie().getId().equals(movieId))
                .filter(s -> s.getScreen().getTheatre().getCity().equalsIgnoreCase(city))
                .toList();
    }
}
