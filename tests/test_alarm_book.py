from datetime import datetime, time, timedelta

import pytest

from jolt.models import Alarm
from jolt.scheduler import AlarmBook, State, next_occurrence

NOW = datetime(2026, 11, 30, 7)  # Monday


def test_multiple_alarms_are_independent():
    book = AlarmBook()
    first = book.add(Alarm(time(9)), NOW)
    second = book.add(Alarm(time(8)), NOW)
    assert first != second
    assert book.upcoming()[0] == second
    assert len(book.entries) == 2
    assert book.poll(NOW + timedelta(hours=1)) is book.entries[second]
    book.finish(NOW + timedelta(hours=1))
    assert book.entries[second].state is State.DISABLED
    assert book.upcoming()[0] == first


def test_simultaneous_alarms_are_queued():
    book = AlarmBook()
    first = book.add(Alarm(time(8)), NOW)
    second = book.add(Alarm(time(8)), NOW)
    due = NOW + timedelta(hours=1)
    assert book.poll(due) is book.entries[first]
    assert book.poll(due) is None
    book.finish(due)
    assert book.poll(due) is book.entries[second]


def test_snooze_does_not_change_other_due_times():
    book = AlarmBook()
    first = book.add(Alarm(time(8)), NOW)
    second = book.add(Alarm(time(8, 1)), NOW)
    due = NOW + timedelta(hours=1)
    book.poll(due)
    book.finish(due, snooze=True)
    assert book.entries[first].due == due + timedelta(minutes=5)
    assert book.entries[second].due == due + timedelta(minutes=1)
    assert book.poll(due + timedelta(minutes=1)) is book.entries[second]


def test_edit_disabled_alarm_stays_disabled():
    book = AlarmBook()
    key = book.add(Alarm(time(8)), NOW)
    book.toggle(key, NOW)
    book.edit(key, Alarm(time(9), 'Edited'), NOW)
    assert book.entries[key].state is State.DISABLED
    assert book.entries[key].alarm.label == 'Edited'
    assert book.upcoming() is None
    book.toggle(key, NOW)
    assert book.entries[key].due.hour == 9


def test_delete_only_removes_selected_alarm():
    book = AlarmBook()
    first = book.add(Alarm(time(8)), NOW)
    second = book.add(Alarm(time(9)), NOW)
    book.remove(first)
    assert list(book.entries) == [second]


def test_edit_armed_alarm_changes_order():
    book = AlarmBook()
    first = book.add(Alarm(time(8)), NOW)
    second = book.add(Alarm(time(9)), NOW)
    book.edit(second, Alarm(time(7, 30)), NOW)
    assert book.upcoming()[0] == second
    assert book.entries[first].due.hour == 8


def test_repeat_on_selected_weekday():
    alarm = Alarm(time(8), repeat_days=(2, 4))
    assert next_occurrence(alarm, NOW) == datetime(2026, 12, 2, 8)


def test_repeat_today_after_due_rolls_a_week():
    alarm = Alarm(time(6), repeat_days=(0,))
    assert next_occurrence(alarm, NOW) == datetime(2026, 12, 7, 6)


def test_recurring_dismiss_rearms():
    book = AlarmBook()
    key = book.add(Alarm(time(8), repeat_days=(0, 2)), NOW)
    due = NOW + timedelta(hours=1)
    book.poll(due)
    book.finish(due)
    assert book.entries[key].state is State.ARMED
    assert book.entries[key].due == datetime(2026, 12, 2, 8)


def test_recurring_snooze_and_dismiss():
    book = AlarmBook()
    key = book.add(Alarm(time(8), repeat_days=(0, 2)), NOW)
    due = NOW + timedelta(hours=1)
    book.poll(due)
    book.finish(due, snooze=True)
    snoozed = due + timedelta(minutes=5)
    assert book.poll(snoozed) is book.entries[key]
    book.finish(snoozed)
    assert book.entries[key].due == datetime(2026, 12, 2, 8)


@pytest.mark.parametrize('days', [(-1,), (7,), ('Mon',), (True,)])
def test_invalid_weekdays(days):
    with pytest.raises(ValueError):
        Alarm(time(8), repeat_days=days)


def test_repeat_days_normalized():
    assert Alarm(time(8), repeat_days=(4, 0, 4)).repeat_days == (0, 4)


def test_active_alarm_cannot_be_removed_or_edited():
    book = AlarmBook()
    key = book.add(Alarm(time(8)), NOW)
    book.poll(NOW + timedelta(hours=1))
    with pytest.raises(ValueError):
        book.remove(key)
    with pytest.raises(ValueError):
        book.edit(key, Alarm(time(9)), NOW)
