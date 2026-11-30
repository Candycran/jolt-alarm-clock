from datetime import datetime, time, timedelta

import pytest

from jolt.models import Alarm, parse_time
from jolt.scheduler import Scheduler, State, next_occurrence


@pytest.mark.parametrize(('h', 'm', 's', 'period', 'expected'), [
    ('12', '00', '00', 'AM', time(0)),
    ('12', '00', '00', 'PM', time(12)),
    ('01', '02', '03', 'PM', time(13, 2, 3)),
    ('1', '2', '3', 'AM', time(1, 2, 3)),
])
def test_valid_times(h, m, s, period, expected):
    assert parse_time(h, m, s, period) == expected


@pytest.mark.parametrize('parts', [
    ('00', '00', '00', 'AM'), ('13', '00', '00', 'AM'),
    ('12', '60', '00', 'AM'), ('12', '00', '60', 'AM'),
    ('12', '00', '00', 'XX'), ('', '00', '00', 'AM'),
    ('aa', '00', '00', 'AM'), ('-1', '00', '00', 'AM'),
    ('001', '00', '00', 'AM'), ('²', '00', '00', 'AM'),
])
def test_invalid_times(parts):
    with pytest.raises(ValueError):
        parse_time(*parts)


def test_next_occurrence_today():
    assert next_occurrence(Alarm(time(8)), datetime(2026, 11, 30, 7)) == datetime(2026, 11, 30, 8)


def test_next_occurrence_tomorrow():
    assert next_occurrence(Alarm(time(8)), datetime(2026, 11, 30, 9)) == datetime(2026, 12, 1, 8)


def test_equal_time_rolls_over():
    assert next_occurrence(Alarm(time(8)), datetime(2026, 11, 30, 8)) == datetime(2026, 12, 1, 8)


def test_delayed_callback_rings_once():
    scheduler = Scheduler()
    now = datetime(2026, 11, 30, 7, 59, 59)
    scheduler.set_alarm(Alarm(time(8)), now)
    assert not scheduler.poll(now)
    assert scheduler.poll(now + timedelta(seconds=3))
    assert scheduler.state is State.RINGING
    assert not scheduler.poll(now + timedelta(seconds=4))


def test_disable_prevents_ring():
    scheduler = Scheduler()
    now = datetime(2026, 11, 30, 7)
    scheduler.set_alarm(Alarm(time(8)), now)
    scheduler.disable()
    assert not scheduler.poll(now + timedelta(hours=2))
    assert scheduler.remaining_seconds(now) is None


def test_enable_reschedules():
    scheduler = Scheduler()
    now = datetime(2026, 11, 30, 7)
    scheduler.set_alarm(Alarm(time(8)), now)
    scheduler.disable()
    scheduler.enable(now + timedelta(hours=2))
    assert scheduler.due == datetime(2026, 12, 1, 8)


def test_snooze():
    scheduler = Scheduler()
    now = datetime(2026, 11, 30, 7, 59, 59)
    scheduler.set_alarm(Alarm(time(8)), now)
    ringing_at = now + timedelta(seconds=1)
    assert scheduler.poll(ringing_at)
    scheduler.snooze(ringing_at)
    assert scheduler.remaining_seconds(ringing_at) == 300
    assert not scheduler.poll(ringing_at + timedelta(seconds=299))
    assert scheduler.poll(ringing_at + timedelta(seconds=300))


def test_remove():
    scheduler = Scheduler()
    now = datetime(2026, 11, 30, 7)
    scheduler.set_alarm(Alarm(time(8)), now)
    scheduler.remove()
    assert scheduler.alarm is None
    assert scheduler.state is State.DISABLED
    assert scheduler.due is None


def test_countdown_rounds_up():
    scheduler = Scheduler()
    now = datetime(2026, 11, 30, 7, 59, 59, 500000)
    scheduler.set_alarm(Alarm(time(8)), now)
    assert scheduler.remaining_seconds(now) == 1


def test_replacing_alarm_replaces_due():
    scheduler = Scheduler()
    now = datetime(2026, 11, 30, 7)
    scheduler.set_alarm(Alarm(time(8)), now)
    scheduler.set_alarm(Alarm(time(9)), now)
    assert not scheduler.poll(datetime(2026, 11, 30, 8))
    assert scheduler.poll(datetime(2026, 11, 30, 9))


def test_invalid_sound_and_label():
    with pytest.raises(ValueError):
        Alarm(time(8), sound='Unknown')
    with pytest.raises(ValueError):
        Alarm(time(8), label='a' * 61)
