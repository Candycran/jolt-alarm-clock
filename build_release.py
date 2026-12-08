"""Build and archive Jolt's Windows x64 distribution from the active environment."""

import argparse
import filecmp
import hashlib
import platform
import shutil
import subprocess
import sys
from importlib import metadata
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DIST = ROOT / 'dist' / 'Jolt'
VERSION = '1.0.0'
ARCHIVE = f'Jolt-v{VERSION}-Windows-x64'
PACKAGES = ('customtkinter', 'Pillow', 'pygame', 'darkdetect', 'packaging', 'pyinstaller')
FONTS = ('Regular', 'Medium', 'SemiBold', 'Bold')
ICONS = ('add', 'alarm', 'alarm_add', 'alarm_off', 'close', 'delete', 'edit',
         'keyboard_arrow_down', 'keyboard_arrow_up', 'snooze', 'volume_up')
COLORS = ('white', 'muted', 'dark', 'yellow', 'orange', 'danger')


def required_assets() -> list[str]:
    paths = [
        'images/jolt_mascot.png', 'images/jolt_header.png', 'images/jolt_ringing.gif', 'icons/jolt.ico', 'icons/jolt_app.png',
        'icons/MATERIAL_SYMBOLS_LICENSE.txt',
        'fonts/chakra_petch/OFL.txt', 'fonts/jetbrains_mono/OFL.txt',
        'sounds/classic_bell.wav', 'sounds/digital_chime.wav',
        'sounds/sharp_pulse.wav', 'sounds/soft_marimba.wav',
    ]
    paths.extend(f'fonts/chakra_petch/ChakraPetch-{weight}.ttf' for weight in FONTS)
    paths.extend(f'fonts/jetbrains_mono/JetBrainsMono-{weight}.ttf' for weight in FONTS)
    paths.extend(f'icons/interface/{color}/{icon}.png' for color in COLORS for icon in ICONS)
    return paths


def verify_assets(directory: Path) -> None:
    missing = [name for name in required_assets()
               if not (directory / name).is_file() or (directory / name).stat().st_size == 0]
    if missing:
        raise SystemExit('Missing or empty runtime assets:\n' + '\n'.join(missing))


def run(*args: str) -> None:
    subprocess.run([sys.executable, *args], cwd=ROOT, check=True)


def copy_notices() -> None:
    """Preserve available upstream notice files; review completeness before publishing."""
    target = DIST / 'third-party-licenses'
    target.mkdir(exist_ok=True)
    inventory = []
    for name in PACKAGES:
        dist = metadata.distribution(name)
        inventory.append(f'{name}=={dist.version}')
        for item in dist.files or ():
            path = Path(item)
            if any(marker in path.name.lower() for marker in ('license', 'licence', 'lgpl', 'copying', 'notice', 'copyright')):
                source = Path(dist.locate_file(item))
                if source.is_file() and '..' not in path.parts and not path.is_absolute():
                    destination = target / name / path
                    destination.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(source, destination)
    python_home = Path(sys.base_prefix)
    for relative in ('LICENSE.txt', 'tcl/tcl8.6/license.terms', 'tcl/tk8.6/license.terms'):
        source = python_home / relative
        if source.is_file():
            destination = target / 'python-runtime' / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, destination)
    (DIST / 'BUILD-INFO.txt').write_text(
        f'Jolt {VERSION}\nPython {platform.python_version()}\nWindows x64\n' + '\n'.join(inventory) + '\n',
        encoding='utf-8',
    )
    for filename in ('README.md', 'CHANGELOG.md', 'ASSETS.md', 'THIRD_PARTY_NOTICES.md', 'LICENSE'):
        if (ROOT / filename).is_file():
            shutil.copy2(ROOT / filename, DIST / filename)
    for relative in ('docs/RELEASING.md', 'docs/screenshots/home.png',
                     'docs/screenshots/create.png', 'docs/screenshots/alarm-ringing.png'):
        source = ROOT / relative
        if source.is_file():
            destination = DIST / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, destination)


def build() -> None:
    verify_assets(ROOT / 'assets')
    run('-m', 'pip', 'check')
    run('-m', 'pytest', '-q')
    run('-m', 'ruff', 'check', 'main.py', 'jolt', 'tests', 'build_release.py')
    run('-m', 'compileall', '-q', 'main.py', 'jolt', 'tests', 'build_release.py', 'fetch_assets.py')
    (ROOT / 'build').mkdir(exist_ok=True)
    run('-m', 'PyInstaller', '--noconfirm', '--clean', '--onedir', '--windowed',
        '--noupx', '--name', 'Jolt', '--icon', str(ROOT / 'assets/icons/jolt.ico'),
        '--collect-data', 'customtkinter', '--hidden-import', 'PIL._tkinter_finder',
        '--add-data', f'{ROOT / "assets"}:assets', '--specpath', 'build',
        '--workpath', 'build/pyinstaller', '--distpath', 'dist', str(ROOT / 'main.py'))
    verify_bundle()
    copy_notices()
    print(f'Build ready: {DIST / "Jolt.exe"}')
    print('Complete the packaged-app tests and licence review before running --archive.')


def verify_bundle() -> None:
    if not (DIST / 'Jolt.exe').is_file():
        raise SystemExit('No Jolt.exe found. Build Jolt first.')
    verify_assets(DIST / '_internal' / 'assets')


def archive() -> None:
    verify_bundle()
    expected = [ROOT / 'assets' / name for name in required_assets()]
    expected.extend(ROOT / name for name in (
        'README.md', 'CHANGELOG.md', 'ASSETS.md', 'THIRD_PARTY_NOTICES.md',
        'docs/RELEASING.md', 'docs/screenshots/home.png',
        'docs/screenshots/create.png', 'docs/screenshots/alarm-ringing.png',
    ))
    if (ROOT / 'LICENSE').is_file():
        expected.append(ROOT / 'LICENSE')
    stale = []
    for source in expected:
        relative = source.relative_to(ROOT)
        target = DIST / '_internal' / relative if relative.parts[0] == 'assets' else DIST / relative
        if not source.is_file() or not target.is_file() or not filecmp.cmp(source, target, shallow=False):
            stale.append(relative.as_posix())
    if stale:
        raise SystemExit('Build is missing or has outdated files. Rebuild and retest:\n' + '\n'.join(stale))
    if not (DIST / 'BUILD-INFO.txt').is_file():
        raise SystemExit('Incomplete build. Run the build command again.')
    path = Path(shutil.make_archive(str(ROOT / 'dist' / ARCHIVE), 'zip', DIST.parent, DIST.name))
    with path.open('rb') as stream:
        digest = hashlib.file_digest(stream, 'sha256').hexdigest()
    checksum = path.with_name(path.name + '.sha256')
    checksum.write_text(f'{digest}  {path.name}\n', encoding='ascii')
    print(f'Archive: {path}\nSHA-256: {digest}\nChecksum file: {checksum}')


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--check', action='store_true', help='Check source runtime assets only.')
    group.add_argument('--archive', action='store_true', help='Zip the tested build and create its checksum.')
    args = parser.parse_args()
    if args.check:
        verify_assets(ROOT / 'assets')
        print('All required runtime assets are present.')
        return
    if sys.platform != 'win32' or platform.machine().lower() not in ('amd64', 'x86_64') or sys.maxsize <= 2**32:
        raise SystemExit('Build this Windows x64 release with 64-bit Python on x64 Windows.')
    if args.archive:
        archive()
    else:
        build()


if __name__ == '__main__':
    main()
