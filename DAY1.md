# Jolt | Day 1 core development

This is an incremental source patch for the existing `jolt-alarm-clock` repository, not a replacement project. Copy the contents into the repository root, merging the existing `assets`, `jolt` and `tests` folders. The only new runtime asset is `assets/images/jolt_ringing.gif`; keep all downloaded fonts, icons and sounds. No font files are included in this patch.

## Run in VS Code (PowerShell)

```powershell
.\.venv\Scripts\Activate.ps1
python -m pytest -q
python -m compileall -q main.py jolt tests
python -m ruff check main.py jolt tests
python main.py
```

## Scope

Single alarm, live time/date, label, four built-in sounds and preview, second-level precision, next alarm countdown, editing, enable/disable, confirmed deletion, ringing window, accepted Canva mascot animation and five-minute snooze. Closing the app loses the in-memory alarm. Multiple alarms, recurrence, custom sounds and persistence follow on Day 2. Keep Jolt open and the computer awake. A time at or before the current time is scheduled for tomorrow. Dismissing disables the one-time alarm; enabling again schedules its original time. Snooze reschedules only the current occurrence.

The GIF uses the supplied 5-second Canva clip, cropped around its stationary orb, with a transparent circular mask. Both short and long hands move as in the approved clip. 75 frames, 320x320, 70 ms/frame, infinite loop (5.25 seconds). The source clip may jump slightly at its loop seam; no guarantee of seamless motion. Static fallback if GIF loading fails.

## Verification

The 25 headless tests and compilation were run in the preparation environment. CustomTkinter and Pygame are unavailable there, so GUI, Windows font registration, audio playback, linting, DPI scaling and actual animation playback still need local validation. No Windows executable is included yet.

## Manual acceptance checks

1. Launch; compare home with Stitch. Verify typography, clock, date, and empty state.
2. Create an alarm about 30 seconds ahead; choose a label and sound. Preview before saving.
3. Verify the alarm card and countdown, then wait for the audible alarm and animated ringing screen.
4. Dismiss; check sound stops and alarm becomes disabled. Re-enable; check next occurrence.
5. Edit to another near-future time; toggle off; confirm it does not ring.
6. Try hour 00, minute 60, or text; verify validation. Cancel must preserve existing alarm.
7. Trigger again, snooze; verify audio stops, countdown is five minutes, and it rings again at the snoozed time.
8. Delete with confirmation; check empty state. Close and reopen; no alarm should persist until Day 2.
9. Resize the window; check buttons remain accessible. Verify fonts and animation on your Windows display.

Commit after approval:

```powershell
git add main.py jolt tests assets/images/jolt_ringing.gif DAY1.md
git diff --cached --stat
git commit -m "feat: implement Jolt core alarm clock and ringing interface"
git push
```
