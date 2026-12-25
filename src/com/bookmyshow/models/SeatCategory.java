package com.bookmyshow.models;

public enum SeatCategory {
    SILVER(150.0),
    GOLD(250.0),
    PLATINUM(400.0);

    private final double price;

    SeatCategory(double price) {
        this.price = price;
    }

    public double getPrice() {
        return price;
    }
}
