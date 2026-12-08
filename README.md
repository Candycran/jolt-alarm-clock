# Jolt

Jolt is a lightweight, offline desktop alarm clock for Windows, developed in Python. It began as a small Tkinter project and was rebuilt with an event-driven alarm engine, a custom desktop interface and persistent local storage.

## Features

- Live digital clock, date and next-alarm countdown.
- Multiple independently managed alarms with second-level precision.
- One-time alarms and recurring weekday schedules.
- Alarm labels, enable/disable controls, editing and deletion.
- Four built-in alarm tones, previews and imported WAV, MP3 or OGG sounds (up to 25 MB).
- Five-minute snooze, dismiss and an animated clock-hand mascot while ringing.
- Automatic local saving, restart recovery and protection against incomplete storage writes.
- Dark interface based on the original Jolt design, using Chakra Petch and JetBrains Mono.


## Application Preview

### Home

![Jolt Home Screen](docs/screenshots/home.png)

### Create and Edit Alarms

![Jolt Alarm Editor](docs/screenshots/create.png)

### Active Alarm

![Jolt Ringing Screen](docs/screenshots/alarm-ringing.png)


## Run the Windows application

Download the Windows x64 ZIP from the repository's [Releases](https://github.com/Candycran/jolt-alarm-clock/releases) page. Extract the entire archive and open `Jolt/Jolt.exe`. Keep the `_internal` folder beside the executable. Python and VS Code are not required to run the packaged application.

Jolt is designed for Windows 10 and Windows 11 x64. The application must remain running and the computer must remain awake for alarms to ring on schedule. It does not run in the background after closing, wake a sleeping computer or provide guaranteed critical alerts. Use only one instance at a time. A portable build is not a signed installer.

## Run from source

Use 64-bit Python 3.13 on Windows. From the repository root in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python build_release.py --check
python main.py
```

If required fonts or icons are missing, run `python fetch_assets.py` once with an internet connection, then repeat the asset check. See [ASSETS.md](ASSETS.md) for asset details and licensing.

## Architecture

| Module | Responsibility |
| --- | --- |
| `main.py` | Application entry point |
| `jolt/app.py` | Main window and application controller |
| `jolt/dialogs.py` | Alarm editor and ringing window |
| `jolt/models.py` | Validated alarm data and time conversion |
| `jolt/scheduler.py` | Alarm state transitions, recurrence and scheduling |
| `jolt/storage.py` | Versioned JSON storage and recovery |
| `jolt/audio.py` | Audio playback and preview |
| `jolt/custom_audio.py` | Local audio import and filename handling |
| `jolt/theme.py` | Colours, typography and portable resource paths |
| `tests/` | Scheduling, validation, storage and audio-import tests |

The scheduler uses Tk's event loop rather than unmanaged background threads. Checking whether an alarm is due or overdue avoids relying on an exact one-second match. An explicit state machine prevents an occurrence from ringing repeatedly. Simultaneous alarms are handled one at a time in scheduled order.

## Local data and privacy

Jolt stores personal alarms in `%LOCALAPPDATA%\Jolt\alarms.json` and imported sounds in `%LOCALAPPDATA%\Jolt\sounds`. These files are separate from the application and are not intended for Git. No account or network connection is required for normal use.

Future alarms and snoozes are restored at launch. One-time alarms missed while the app was closed are disabled; recurring alarms advance to the next scheduled occurrence. Corrupt saved records are preserved in a uniquely named backup when possible. Unused imported audio files are retained locally until removed manually.

## Development and testing

```powershell
python -m pytest -q
python -m compileall -q main.py jolt tests build_release.py fetch_assets.py
python -m ruff check main.py jolt tests build_release.py
python -m pip check
```

The test suite covers time conversion, alarm state transitions, multiple alarms, recurrence, snooze, JSON persistence, failure recovery and audio-import validation. Automated tests do not replace manual testing of the Windows interface, audio devices or packaged application.

## Build a Windows release

With the approved source and assets in place, use the active virtual environment:

```powershell
python build_release.py
```

The build uses PyInstaller in one-directory mode and produces `dist/Jolt/Jolt.exe`. After testing the complete folder outside VS Code and reviewing the distribution licences, run:

```powershell
python build_release.py --archive
```

See [the release guide](docs/RELEASING.md) for release verification and [CHANGELOG.md](CHANGELOG.md) for release changes.

## Attribution

Jolt uses Python, CustomTkinter, Pillow, Pygame, Chakra Petch, JetBrains Mono and Material Symbols. See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) for upstream sources and redistribution requirements. The mascot and its animation are project assets; their redistribution is subject to applicable rights. Third-party assets retain their own licences.
