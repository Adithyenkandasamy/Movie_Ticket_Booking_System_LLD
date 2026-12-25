package com.bookmyshow.models;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Objects;

public class Theatre {
    private final String id;
    private final String name;
    private final String city;
    private final List<Screen> screens;

    public Theatre(String id, String name, String city) {
        this.id = Objects.requireNonNull(id, "Theatre id cannot be null");
        this.name = Objects.requireNonNull(name, "Theatre name cannot be null");
        this.city = Objects.requireNonNull(city, "City cannot be null");
        this.screens = new ArrayList<>();
    }

    public void addScreen(Screen screen) {
        this.screens.add(Objects.requireNonNull(screen, "Screen cannot be null"));
    }

    public String getId() { return id; }
    public String getName() { return name; }
    public String getCity() { return city; }
    public List<Screen> getScreens() { return Collections.unmodifiableList(screens); }
}
