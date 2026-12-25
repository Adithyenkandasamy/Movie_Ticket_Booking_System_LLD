package com.bookmyshow.exceptions;

public class SeatPermanentlyUnavailableException extends RuntimeException {
    public SeatPermanentlyUnavailableException(String message) {
        super(message);
    }
}
