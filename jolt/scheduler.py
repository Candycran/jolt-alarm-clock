"""Alarm state machines and independent multi-alarm scheduling."""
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
    if not alarm.repeat_days:
        return target if target > now else target + timedelta(days=1)
    for offset in range(8):
        candidate = target + timedelta(days=offset)
        if candidate > now and candidate.weekday() in alarm.repeat_days:
            return candidate
    raise ValueError('No valid repeat day.')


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


class AlarmBook:
    """Manage independent alarms; ring one at a time in due-time order."""

    def __init__(self):
        self.entries: dict[int, Scheduler] = {}
        self.next_id = 1
        self.ringing_id: int | None = None

    def add(self, alarm: Alarm, now: datetime) -> int:
        key = self.next_id
        self.next_id += 1
        scheduler = Scheduler()
        scheduler.set_alarm(alarm, now)
        self.entries[key] = scheduler
        return key

    def edit(self, key: int, alarm: Alarm, now: datetime) -> None:
        scheduler = self.entries[key]
        if scheduler.state is State.RINGING:
            raise ValueError('Dismiss or snooze the ringing alarm first.')
        enabled = scheduler.state is not State.DISABLED
        scheduler.set_alarm(alarm, now)
        if not enabled:
            scheduler.disable()

    def toggle(self, key: int, now: datetime) -> None:
        scheduler = self.entries[key]
        if scheduler.state is State.DISABLED:
            scheduler.enable(now)
        elif scheduler.state is State.ARMED:
            scheduler.disable()

    def remove(self, key: int) -> None:
        if key == self.ringing_id:
            raise ValueError('Dismiss or snooze the ringing alarm first.')
        del self.entries[key]

    def upcoming(self) -> tuple[int, Scheduler] | None:
        armed = [(key, item) for key, item in self.entries.items()
                 if item.state is State.ARMED and item.due is not None]
        return min(armed, key=lambda pair: (pair[1].due, pair[0])) if armed else None

    def poll(self, now: datetime) -> Scheduler | None:
        if self.ringing_id is not None:
            return None
        upcoming = self.upcoming()
        if upcoming is not None:
            key, scheduler = upcoming
            if scheduler.poll(now):
                self.ringing_id = key
                return scheduler
        return None

    def finish(self, now: datetime, *, snooze: bool = False) -> None:
        if self.ringing_id is None:
            return
        scheduler = self.entries[self.ringing_id]
        if snooze:
            scheduler.snooze(now)
        elif scheduler.alarm.repeat_days:
            scheduler.enable(now)
        else:
            scheduler.disable()
        self.ringing_id = None
