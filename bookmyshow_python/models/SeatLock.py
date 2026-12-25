from dataclasses import dataclass
from datetime import datetime, timedelta, timezone


@dataclass
class SeatLock:
    seat_id: str
    show_id: str
    locked_by_user_id: str
    lock_time: datetime
    timeout_in_seconds: int

    def is_expired(self) -> bool:
        return datetime.now(timezone.utc) > (
            self.lock_time + timedelta(seconds=self.timeout_in_seconds)
        )
