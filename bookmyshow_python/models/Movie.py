from dataclasses import dataclass


@dataclass
class Movie:
    id: str
    title: str
    duration_in_minutes: int
