package com.bookmyshow.models;

import java.util.Objects;

public class Movie {
    private final String id;
    private final String name;
    private final int durationInMinutes;

    public Movie(String id, String name, int durationInMinutes) {
        this.id = Objects.requireNonNull(id, "Movie id cannot be null");
        this.name = Objects.requireNonNull(name, "Movie name cannot be null");
        this.durationInMinutes = durationInMinutes;
    }

    public String getId() { return id; }
    public String getName() { return name; }
    public int getDurationInMinutes() { return durationInMinutes; }

    @Override
    public boolean equals(Object o) {
        if (this == o) return true;
        if (!(o instanceof Movie movie)) return false;
        return Objects.equals(id, movie.id);
    }

    @Override
    public int hashCode() {
        return Objects.hash(id);
    }
}
