from dataclasses import dataclass
from bookmyshow_python.models.Movie import Movie
from bookmyshow_python.models.Screen import Screen


@dataclass
class Show:
    id: str
    movie: Movie
    screen: Screen
    start_time: int
    end_time: int
