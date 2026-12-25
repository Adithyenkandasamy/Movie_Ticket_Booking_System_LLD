package com.bookmyshow.controllers;

import com.bookmyshow.models.Screen;
import com.bookmyshow.models.SeatCategory;
import com.bookmyshow.models.Theatre;
import com.bookmyshow.services.TheatreService;

import java.util.List;

public class TheatreController {
    private final TheatreService theatreService;

    public TheatreController(TheatreService theatreService) {
        this.theatreService = theatreService;
    }

    public String createTheatre(String theatreName, String city) {
        return theatreService.createTheatre(theatreName, city).getId();
    }

    public String createScreenInTheatre(String screenName, String theatreId) {
        Theatre theatre = theatreService.getTheatre(theatreId);
        return theatreService.createScreenInTheatre(screenName, theatre).getId();
    }

    public String createSeatInScreen(int rowNo, int seatNo, SeatCategory category, String screenId) {
        Screen screen = theatreService.getScreen(screenId);
        return theatreService.createSeatInScreen(rowNo, seatNo, category, screen).getId();
    }

    public List<Theatre> getTheatresByCity(String city) {
        return theatreService.getTheatresByCity(city);
    }
}
