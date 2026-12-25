package com.bookmyshow.models;

import java.util.Objects;

public class Seat {
    private final String id;
    private final int rowNo;
    private final int seatNo;
    private final SeatCategory seatCategory;

    public Seat(String id, int rowNo, int seatNo, SeatCategory seatCategory) {
        this.id = Objects.requireNonNull(id, "Seat id cannot be null");
        this.rowNo = rowNo;
        this.seatNo = seatNo;
        this.seatCategory = Objects.requireNonNull(seatCategory, "Seat category cannot be null");
    }

    public String getId() { return id; }
    public int getRowNo() { return rowNo; }
    public int getSeatNo() { return seatNo; }
    public SeatCategory getSeatCategory() { return seatCategory; }

    @Override
    public boolean equals(Object o) {
        if (this == o) return true;
        if (!(o instanceof Seat seat)) return false;
        return Objects.equals(id, seat.id);
    }

    @Override
    public int hashCode() {
        return Objects.hash(id);
    }

    @Override
    public String toString() {
        return "Seat{" + id + " R" + rowNo + "-S" + seatNo + " " + seatCategory + "}";
    }
}
