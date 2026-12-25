from dataclasses import dataclass, field
from bookmyshow_python.models.Screen import Screen


@dataclass
class Cinema:
    id: str
    name: str
    city: str
    screens: list[Screen] = field(default_factory=list)
