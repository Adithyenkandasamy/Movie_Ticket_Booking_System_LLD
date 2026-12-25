package com.bookmyshow.models;

import java.time.Instant;
import java.util.Objects;

public class Show {
    private final String id;
    private final Movie movie;
    private final Screen screen;
    private final Instant startTime;
    private final int durationInSeconds;

    public Show(String id, Movie movie, Screen screen, Instant startTime, int durationInSeconds) {
        this.id = Objects.requireNonNull(id, "Show id cannot be null");
        this.movie = Objects.requireNonNull(movie, "Movie cannot be null");
        this.screen = Objects.requireNonNull(screen, "Screen cannot be null");
        this.startTime = Objects.requireNonNull(startTime, "Start time cannot be null");
        this.durationInSeconds = durationInSeconds;
    }

    public String getId() { return id; }
    public Movie getMovie() { return movie; }
    public Screen getScreen() { return screen; }
    public Instant getStartTime() { return startTime; }
    public int getDurationInSeconds() { return durationInSeconds; }

    @Override
    public boolean equals(Object o) {
        if (this == o) return true;
        if (!(o instanceof Show show)) return false;
        return Objects.equals(id, show.id);
    }

    @Override
    public int hashCode() {
        return Objects.hash(id);
    }
}
