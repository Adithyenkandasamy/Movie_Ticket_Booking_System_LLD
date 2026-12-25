from dataclasses import dataclass, field
from bookmyshow_python.models.Seat import Seat


@dataclass
class Screen:
    id: str
    name: str
    seats: list[Seat] = field(default_factory=list)
