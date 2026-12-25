package com.bookmyshow.services;

import com.bookmyshow.exceptions.NotFoundException;
import com.bookmyshow.models.Screen;
import com.bookmyshow.models.Seat;
import com.bookmyshow.models.SeatCategory;
import com.bookmyshow.models.Theatre;

import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;

public class TheatreService {
    private final Map<String, Theatre> theatres = new ConcurrentHashMap<>();
    private final Map<String, Screen> screens = new ConcurrentHashMap<>();
    private final Map<String, Seat> seats = new ConcurrentHashMap<>();

    public Theatre createTheatre(String theatreName, String city) {
        String id = UUID.randomUUID().toString();
        Theatre theatre = new Theatre(id, theatreName, city);
        theatres.put(id, theatre);
        return theatre;
    }

    public Screen createScreenInTheatre(String screenName, Theatre theatre) {
        String id = UUID.randomUUID().toString();
        Screen screen = new Screen(id, screenName, theatre);
        theatre.addScreen(screen);
        screens.put(id, screen);
        return screen;
    }

    public Seat createSeatInScreen(int rowNo, int seatNo, SeatCategory category, Screen screen) {
        String id = UUID.randomUUID().toString();
        Seat seat = new Seat(id, rowNo, seatNo, category);
        screen.addSeat(seat);
        seats.put(id, seat);
        return seat;
    }

    public Theatre getTheatre(String theatreId) {
        Theatre theatre = theatres.get(theatreId);
        if (theatre == null) {
            throw new NotFoundException("Theatre not found with id: " + theatreId);
        }
        return theatre;
    }

    public Screen getScreen(String screenId) {
        Screen screen = screens.get(screenId);
        if (screen == null) {
            throw new NotFoundException("Screen not found with id: " + screenId);
        }
        return screen;
    }

    public Seat getSeat(String seatId) {
        Seat seat = seats.get(seatId);
        if (seat == null) {
            throw new NotFoundException("Seat not found with id: " + seatId);
        }
        return seat;
    }

    public List<Theatre> getTheatresByCity(String city) {
        return theatres.values().stream()
                .filter(t -> t.getCity().equalsIgnoreCase(city))
                .toList();
    }
}
