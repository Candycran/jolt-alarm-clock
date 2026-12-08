# Changelog

## 1.0.0

Initial Jolt release, based on the redevelopment of the original Python alarm clock.

### Added

- Dark Jolt desktop interface, live clock, next-alarm countdown and animated ringing mascot.
- Multiple alarms, labels, second-level precision, repeat days, independent controls, snooze and dismiss.
- Built-in tones and custom audio imports with previews.
- Automatic JSON persistence and restart recovery, with backup of invalid saved data.
- Automated tests for scheduling, data validation, persistence and audio import.
- Repeatable Windows x64 packaging and release verification instructions.

### Changed

- Replaced machine-specific asset paths and unmanaged alarm threads with portable paths and event-driven scheduling.
- Separated application logic, GUI, audio and persistence into Python modules.

### Limitations

- The computer must remain awake and Jolt must remain running for scheduled alerts.
- One application instance is supported; no cross-instance coordination or cloud synchronisation.
- Imported audio files remain in local storage until manually removed.
