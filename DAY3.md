# Jolt Day 3: release checklist

Use the approved Day 2 repository and active virtual environment. This kit does not replace any application modules or runtime assets.

## Preflight

1. Close Jolt. Commit any approved Day 2 changes if not already committed. Review `git status`.
2. Run `python build_release.py --check`, `python -m pip check`, `python -m pytest -q`, `python -m compileall -q main.py jolt tests build_release.py`, and `python -m ruff check main.py jolt tests build_release.py`. Review and fix any failures before building.
3. Audit the active environment's package versions with pip-audit in a separate environment. Do not automatically upgrade packages. Investigate reported vulnerabilities or skipped packages and retest any changes.
4. Check that the repository and staged diff contain no personal data, audio imports, credentials, private paths or raw design references. Inspect the complete Git history before making it public. Keep `build/`, `dist/`, `.venv/` and `design/` ignored.
5. Confirm asset redistribution rights and review dependency licence obligations (see THIRD_PARTY_NOTICES.md). Choose a licence for original code if desired; do not apply that licence to third-party assets.

## Build and test

Run `python build_release.py` on Windows x64. The build script checks required assets, installed dependencies, tests, lint and compilation before invoking PyInstaller. It creates a portable folder at `dist/Jolt/`, including the executable and `_internal` dependencies. Existing output in that folder is replaced. Do not keep personal files in the distribution directory.

Test `Jolt.exe` from File Explorer outside VS Code. Copy the whole `Jolt` folder to a separate directory and test there as well, ideally on a second Windows machine without Python. Close other Jolt instances before testing. Use temporary test alarms and avoid deleting real user data.

- Start and exit the packaged application; verify the icon and both dialogs.
- Check clock, date, fonts, mascot, icons and layout at normal and increased Windows display scaling.
- Create three alarms; edit, toggle and delete individually; verify persistence after restarting.
- Set two alarms for the same time; dismiss or snooze the first and verify the second rings.
- Check recurrence, five-minute snooze, all four built-in sounds, custom audio import/preview, missing-audio fallback and animation.
- Verify that the application works offline, and does not write user files inside the distribution folder.
- If possible test the supported Windows versions on clean machines. Record which machines were actually tested.
- Scan the packaged files using Windows Security. The executable is unsigned unless separately signed; investigate any warnings rather than disabling protection.

After testing and completing licence review, run `python build_release.py --archive`. This generates the ZIP and a SHA-256 checksum under `dist/`. Extract the ZIP into a fresh directory and launch the extracted executable once more.

## Documentation and GitHub

Capture real application screenshots (home with test alarms, create/edit dialog, ringing screen), without personal data, in `docs/screenshots/`. Add them to README if desired. Stage only the release source, documentation and screenshots. Run `git --no-pager diff --cached --check` and review the staged file list. Do not commit `dist/`, `.venv/` or local user data.

After committing and pushing the verified release source, use GitHub Releases to create `v1.0.0` targeting that exact commit. Attach the ZIP and checksum from `dist/`. GitHub automatically provides source archives for the tag. Keep the release as a draft until all checks, redistribution rights and licence requirements are satisfied. If a source-code licence has not been chosen, do not call Jolt open source.

The project is release-ready only after local packaged-app testing and review. A successful automated test run is not evidence that the Windows executable has been tested.
