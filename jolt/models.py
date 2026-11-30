"""Alarm data and validated 12-hour time input."""
from dataclasses import dataclass
from datetime import time

SOUNDS = {
    'Classic Bell': 'classic_bell.wav',
    'Digital Chime': 'digital_chime.wav',
    'Sharp Pulse': 'sharp_pulse.wav',
    'Soft Marimba': 'soft_marimba.wav',
}


def parse_time(hour: str, minute: str, second: str, period: str) -> time:
    parts = (hour.strip(), minute.strip(), second.strip())
    if any(not value.isascii() or not value.isdigit() or len(value) > 2 for value in parts):
        raise ValueError('Enter valid numbers for hours, minutes and seconds.')
    h, m, s = map(int, parts)
    if not 1 <= h <= 12 or not 0 <= m <= 59 or not 0 <= s <= 59:
        raise ValueError('Use hours 1–12 and minutes/seconds 0–59.')
    if period not in ('AM', 'PM'):
        raise ValueError('Select AM or PM.')
    return time(h % 12 + (12 if period == 'PM' else 0), m, s)


@dataclass(frozen=True, slots=True)
class Alarm:
    at: time
    label: str = 'Alarm'
    sound: str = 'Classic Bell'
    repeat_days: tuple[int, ...] = ()

    def __post_init__(self):
        if any(type(day) is not int or not 0 <= day <= 6 for day in self.repeat_days):
            raise ValueError('Repeat days must be Monday through Sunday.')
        object.__setattr__(self, 'repeat_days', tuple(sorted(set(self.repeat_days))))
        if self.sound not in SOUNDS:
            raise ValueError('Choose a supported alarm sound.')
        if len(self.label) > 60:
            raise ValueError('Alarm labels must be 60 characters or fewer.')

    @property
    def display_time(self) -> str:
        return self.at.strftime('%I:%M:%S %p')
