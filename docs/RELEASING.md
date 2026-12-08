# Release process

Jolt is distributed as a portable Windows x64 application. Build and validate releases using 64-bit Python on Windows. Run the following commands from the repository root with the virtual environment activated.

## Preflight

```powershell
python build_release.py --check
python -m pip check
python -m pytest -q
python -m compileall -q main.py jolt tests build_release.py fetch_assets.py
python -m ruff check main.py jolt tests build_release.py
```

Audit the installed dependency versions in a separate environment:

```powershell
$auditEnv = Join-Path $env:TEMP "jolt-audit"
python -m venv $auditEnv
& "$auditEnv\Scripts\python.exe" -m pip install pip-audit
& "$auditEnv\Scripts\python.exe" -m pip_audit --path "$PWD\.venv\Lib\site-packages"
```

Review reported vulnerabilities and skipped packages before distribution. Update affected dependencies only after assessing compatibility and retesting. An audit does not guarantee absence of security issues.

Review source changes, Git history and screenshots for private information. Keep the virtual environment, build output, local application data and private design references out of the repository.

## Build

```powershell
python build_release.py
```

The build produces `dist/Jolt/Jolt.exe` and its supporting `_internal` directory. Keep the complete folder together. Rebuilding replaces the existing distribution directory; never store personal files there.

## Acceptance tests

Test the executable directly from File Explorer, with no other Jolt instance running. Use temporary alarms and keep a backup of any existing personal alarm data before testing storage recovery.

- Confirm launch, exit, icons, fonts, layout and both dialogs at normal and increased display scaling.
- Create, edit, enable, disable and delete several alarms; verify that their states persist after restart.
- Test second-level precision, recurrence, simultaneous alarms, snooze and dismissal.
- Verify the four built-in sounds, imported audio preview, missing-audio fallback and ringing animation.
- Confirm offline use and launch from a different directory, preferably on a clean Windows machine without Python.
- Verify that user files are stored outside the distribution and that no process remains after closing.
- Scan the distribution with Windows Security. Investigate any warnings; do not bypass security protections.

The application is unsigned unless separately signed. Record actual Windows versions and machines tested rather than assuming compatibility.

## Redistribution review

Review [third-party notices](../THIRD_PARTY_NOTICES.md), upstream licence texts, the native libraries actually bundled, required corresponding source and relinking provisions where applicable, and asset redistribution rights. The copied notices are an inventory, not proof of licence compliance. Choose a licence for original source code if desired. Do not describe the project as open source unless an appropriate licence is in place.

## Archive and publish

After packaged-app testing and redistribution review:

```powershell
python build_release.py --archive
Get-FileHash .\dist\Jolt-v1.0.0-Windows-x64.zip -Algorithm SHA256
```

Compare the hash with the generated `.sha256` file. Extract the archive into a fresh directory and perform a final launch test.

Commit and push the verified source, documentation and screenshots. Tag the exact release commit `v1.0.0` on GitHub, and attach the ZIP and checksum to a draft release. Review the release contents and publish only once all checks are complete.

Keep the release archive in `dist/` rather than committing generated binaries to Git.
