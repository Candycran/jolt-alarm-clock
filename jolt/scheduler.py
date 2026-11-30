"""Single-alarm state machine; independent of Tkinter and audio."""
from datetime import datetime, timedelta
from enum import Enum, auto
from math import ceil

from .models import Alarm


class State(Enum):
    DISABLED = auto()
    ARMED = auto()
    RINGING = auto()


def next_occurrence(alarm: Alarm, now: datetime) -> datetime:
    target = datetime.combine(now.date(), alarm.at)
    return target if target > now else target + timedelta(days=1)


class Scheduler:
    def __init__(self):
        self.alarm: Alarm | None = None
        self.due: datetime | None = None
        self.state = State.DISABLED

    def set_alarm(self, alarm: Alarm, now: datetime) -> None:
        self.alarm = alarm
        self.enable(now)

    def enable(self, now: datetime) -> None:
        if self.alarm is None:
            return
        self.due = next_occurrence(self.alarm, now)
        self.state = State.ARMED

    def disable(self) -> None:
        self.state = State.DISABLED
        self.due = None

    def remove(self) -> None:
        self.disable()
        self.alarm = None

    def poll(self, now: datetime) -> bool:
        # >= catches a delayed UI callback, rather than missing an exact second.
        if self.state is State.ARMED and self.due is not None and now >= self.due:
            self.state = State.RINGING
            return True
        return False

    def snooze(self, now: datetime) -> None:
        if self.state is State.RINGING:
            self.due = now + timedelta(minutes=5)
            self.state = State.ARMED

    def remaining_seconds(self, now: datetime) -> int | None:
        if self.state is not State.ARMED or self.due is None:
            return None
        return max(0, ceil((self.due - now).total_seconds()))
