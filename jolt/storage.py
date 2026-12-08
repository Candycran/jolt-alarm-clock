"""Versioned, atomic local alarm storage."""

import json
import os
import tempfile
from contextlib import suppress
from datetime import datetime, time
from pathlib import Path
from uuid import uuid4

from .models import Alarm
from .scheduler import AlarmBook, Scheduler, State


def data_directory() -> Path:
    local = os.environ.get('LOCALAPPDATA')
    return Path(local) / 'Jolt' if local else Path.home() / '.jolt'


class StorageError(RuntimeError):
    """Alarm data could not be safely read or written."""


class AlarmStorage:
    def __init__(self, path: Path):
        self.path = path
        self.writable = True

    def save(self, book: AlarmBook) -> None:
        if not self.writable:
            raise StorageError('Storage is unavailable; existing data was left untouched.')
        records = []
        for key, entry in book.entries.items():
            alarm = entry.alarm
            records.append({
                'id': key, 'time': alarm.at.isoformat(), 'label': alarm.label,
                'sound': alarm.sound, 'repeat_days': list(alarm.repeat_days),
                'enabled': entry.state is not State.DISABLED,
                'due': entry.due.isoformat() if entry.due else None,
            })
        temporary = None
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8',
                                             dir=self.path.parent, delete=False) as stream:
                temporary = Path(stream.name)
                json.dump({'version': 1, 'alarms': records}, stream, indent=2, ensure_ascii=False)
                stream.write('\n')
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temporary, self.path)
        except OSError as exc:
            raise StorageError(f'Unable to save alarms: {exc}') from exc
        finally:
            if temporary is not None:
                with suppress(OSError):
                    temporary.unlink(missing_ok=True)

    def load(self, now: datetime) -> tuple[AlarmBook, str]:
        """Return the book and a warning (if any). Preserve unreadable originals."""
        try:
            raw = self.path.read_text(encoding='utf-8')
        except FileNotFoundError:
            return AlarmBook(), ''
        except (OSError, UnicodeError) as exc:
            self.writable = False
            return AlarmBook(), f'Cannot read saved alarms. File left untouched: {exc}'
        try:
            payload = json.loads(raw)
            if not isinstance(payload, dict) or type(payload.get('version')) is not int:
                raise ValueError('Invalid storage format.')
            if payload['version'] != 1:
                self.writable = False
                return AlarmBook(), 'Unsupported alarm file version. File left untouched.'
            return self._decode(payload, now), ''
        except (ValueError, TypeError, KeyError, OverflowError) as exc:
            backup = self.path.with_name(f'{self.path.stem}.corrupt-{uuid4().hex}.json')
            try:
                self.path.replace(backup)
            except OSError:
                self.writable = False
                return AlarmBook(), 'Saved alarms are invalid and could not be backed up. File left untouched.'
            return AlarmBook(), f'Invalid alarm data ({exc}). Original preserved as {backup.name}.'

    @staticmethod
    def _decode(payload: dict, now: datetime) -> AlarmBook:
        records = payload['alarms']
        if not isinstance(records, list):
            raise TypeError('Expected an alarm list.')
        book = AlarmBook()
        for record in records:
            if not isinstance(record, dict):
                raise TypeError('Invalid alarm record.')
            key = record['id']
            if type(key) is not int or key < 1 or key in book.entries:
                raise ValueError('Invalid or duplicate alarm ID.')
            enabled = record['enabled']
            if type(enabled) is not bool or not isinstance(record['repeat_days'], list):
                raise ValueError('Invalid alarm state or repeat days.')
            at = time.fromisoformat(record['time'])
            if at.tzinfo is not None or at.microsecond:
                raise ValueError('Expected local time with second precision.')
            alarm = Alarm(at, record['label'], record['sound'], tuple(record['repeat_days']))
            due = datetime.fromisoformat(record['due']) if enabled else None
            if due is not None and due.tzinfo is not None:
                raise ValueError('Expected local scheduled time.')
            if not enabled and record['due'] is not None:
                raise ValueError('Disabled alarm must not have a due time.')
            entry = Scheduler()
            entry.alarm = alarm
            if enabled and due >= now:
                entry.due = due
                entry.state = State.ARMED
            elif enabled and alarm.repeat_days:
                entry.enable(now)
            book.entries[key] = entry
        book.next_id = max(book.entries, default=0) + 1
        return book
