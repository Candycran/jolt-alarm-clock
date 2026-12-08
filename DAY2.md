# Jolt: persistence and custom audio milestone

Apply this update to the approved Day 1 repository. The approved layout, existing assets and alarm engine are retained. No new Python packages are required.

## Local data

On Windows Jolt stores alarms in `%LOCALAPPDATA%\Jolt\alarms.json` and imported audio in `%LOCALAPPDATA%\Jolt\sounds`. On other systems the fallback is `~/.jolt`. These are personal application files, not repository files. Use one Jolt process at a time; concurrent instances are not coordinated.

Alarms are saved on create, edit, delete, toggle, snooze, dismiss and normal exit. A versioned JSON format records the next occurrence, with atomic replacement to avoid incomplete writes. A missed one-time alarm is disabled on restart; a recurring alarm advances to its next occurrence. A future snooze is retained. No alarms run while Jolt is closed. While Jolt remains running, a delayed callback can still ring an overdue alarm.

Invalid JSON or invalid records are moved to a uniquely named `alarms.corrupt-*.json` backup if possible. Unknown schema versions and unreadable files are left untouched, and writes are blocked for that session. Write failures are displayed in the home footer, with a confirmation on exit if saving still fails.

Choose **Browse audio...** in the existing sound dropdown to import WAV, MP3 or OGG (up to 25 MB). The file is copied into local application data and checked by attempting playback; it can be previewed with the existing Preview button. If selected audio cannot play at alarm time, Jolt tries Classic Bell and then the system bell. Imported files remain in the sounds folder, including unused imports, until removed manually. They are not distributed with Jolt.

## Verification

```powershell
python -m pytest -q
python -m compileall -q main.py jolt tests
python -m ruff check main.py jolt tests --fix
python -m ruff check main.py jolt tests
python main.py
```

Expected: 64 automated tests pass, subject to the existing local test suite. The Windows GUI, playback and Ruff checks must be verified locally. Test three alarms with distinct labels, repeat days and toggle states. Restart, check all records, edit and delete individual alarms, import and preview an audio file, restart again, test snooze and dismissal, and check that a missing custom file falls back to Classic Bell. To simulate a corrupted JSON file, close Jolt, back up the local data folder, then test with a deliberately invalid JSON file and confirm the recovery warning and preserved backup. Restore the original data only while Jolt is closed.
