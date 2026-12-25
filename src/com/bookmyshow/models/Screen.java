package com.bookmyshow.models;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Objects;

public class Screen {
    private final String id;
    private final String name;
    private final Theatre theatre;
    private final List<Seat> seats;

    public Screen(String id, String name, Theatre theatre) {
        this.id = Objects.requireNonNull(id, "Screen id cannot be null");
        this.name = Objects.requireNonNull(name, "Screen name cannot be null");
        this.theatre = Objects.requireNonNull(theatre, "Theatre cannot be null");
        this.seats = new ArrayList<>();
    }

    public void addSeat(Seat seat) {
        this.seats.add(Objects.requireNonNull(seat, "Seat cannot be null"));
    }

    public String getId() { return id; }
    public String getName() { return name; }
    public Theatre getTheatre() { return theatre; }
    public List<Seat> getSeats() { return Collections.unmodifiableList(seats); }
}
