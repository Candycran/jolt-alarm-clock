import json
from datetime import datetime, time, timedelta

import pytest

from jolt.models import Alarm
from jolt.scheduler import AlarmBook, State
from jolt.storage import AlarmStorage, StorageError

NOW = datetime(2026, 11, 30, 7)


@pytest.fixture
def storage(tmp_path):
    return AlarmStorage(tmp_path / 'alarms.json')


def test_missing_file(storage):
    book, warning = storage.load(NOW)
    assert not book.entries and not warning


def test_round_trip(storage):
    book = AlarmBook()
    one = book.add(Alarm(time(8, 1, 2), 'Morning ☀', repeat_days=(0, 2)), NOW)
    two = book.add(Alarm(time(9), 'Disabled', 'Digital Chime'), NOW)
    book.toggle(two, NOW)
    storage.save(book)
    restored, warning = storage.load(NOW + timedelta(minutes=2))
    assert not warning
    assert restored.entries[one].alarm == book.entries[one].alarm
    assert restored.entries[one].due == book.entries[one].due
    assert restored.entries[two].state is State.DISABLED
    assert restored.add(Alarm(time(10)), NOW) > two


def test_snooze_restored(storage):
    book = AlarmBook()
    key = book.add(Alarm(time(8)), NOW)
    due = NOW + timedelta(hours=1)
    book.poll(due)
    book.finish(due, snooze=True)
    storage.save(book)
    restored, _ = storage.load(due + timedelta(minutes=1))
    assert restored.entries[key].due == due + timedelta(minutes=5)
    assert restored.poll(due + timedelta(minutes=5)) is restored.entries[key]


def test_overdue_one_time_disabled(storage):
    book = AlarmBook()
    key = book.add(Alarm(time(8)), NOW)
    storage.save(book)
    restored, _ = storage.load(NOW + timedelta(hours=2))
    assert restored.entries[key].state is State.DISABLED
    assert restored.entries[key].due is None


def test_overdue_recurring_advances(storage):
    book = AlarmBook()
    key = book.add(Alarm(time(8), repeat_days=(0, 2)), NOW)
    storage.save(book)
    restored, _ = storage.load(NOW + timedelta(hours=2))
    assert restored.entries[key].due == datetime(2026, 12, 2, 8)


def test_dismissal_is_saved(storage):
    book = AlarmBook()
    key = book.add(Alarm(time(8)), NOW)
    due = NOW + timedelta(hours=1)
    book.poll(due)
    book.finish(due)
    storage.save(book)
    restored, _ = storage.load(due)
    assert restored.entries[key].state is State.DISABLED


def test_delete_is_saved(storage):
    book = AlarmBook()
    key = book.add(Alarm(time(8)), NOW)
    storage.save(book)
    book.remove(key)
    storage.save(book)
    assert not storage.load(NOW)[0].entries


@pytest.mark.parametrize('raw', ['{broken', '[]', '{"version":1,"alarms":[{}]}'])
def test_invalid_file_preserved(storage, raw):
    storage.path.write_text(raw, encoding='utf-8')
    book, warning = storage.load(NOW)
    assert warning and not book.entries
    backup, = storage.path.parent.glob('alarms.corrupt-*.json')
    assert backup.read_text(encoding='utf-8') == raw
    storage.save(book)
    assert storage.path.exists()


def test_unknown_version_not_overwritten(storage):
    raw = '{"version":2,"alarms":[]}'
    storage.path.write_text(raw, encoding='utf-8')
    book, warning = storage.load(NOW)
    assert warning
    with pytest.raises(StorageError):
        storage.save(book)
    assert storage.path.read_text(encoding='utf-8') == raw


def test_failed_replace_preserves_previous_file(storage, monkeypatch):
    book = AlarmBook()
    storage.save(book)
    previous = storage.path.read_bytes()
    book.add(Alarm(time(8)), NOW)

    def fail(*args):
        raise OSError('simulated write failure')

    monkeypatch.setattr('jolt.storage.os.replace', fail)
    with pytest.raises(StorageError):
        storage.save(book)
    assert storage.path.read_bytes() == previous
    assert list(storage.path.parent.iterdir()) == [storage.path]


def test_corrupt_record_duplicate_id(storage):
    book = AlarmBook()
    book.add(Alarm(time(8)), NOW)
    storage.save(book)
    payload = json.loads(storage.path.read_text(encoding='utf-8'))
    payload['alarms'].append(payload['alarms'][0])
    storage.path.write_text(json.dumps(payload), encoding='utf-8')
    assert storage.load(NOW)[1]


def test_custom_sound_survives_storage(storage):
    book = AlarmBook()
    sound = 'custom:' + 'a' * 24 + '_morning.wav'
    key = book.add(Alarm(time(8), sound=sound), NOW)
    storage.save(book)
    assert storage.load(NOW)[0].entries[key].alarm.sound == sound
