"""Import supported audio files into Jolt's private local data directory."""

import hashlib
import os
import re
import tempfile
from contextlib import suppress
from pathlib import Path

from .storage import data_directory

MAX_AUDIO_BYTES = 25 * 1024 * 1024
EXTENSIONS = {'.wav', '.mp3', '.ogg'}


def custom_directory() -> Path:
    return data_directory() / 'sounds'


def import_audio(source: Path, directory: Path) -> str:
    suffix = source.suffix.lower()
    if suffix not in EXTENSIONS:
        raise ValueError('Choose a WAV, MP3 or OGG audio file.')
    with source.open('rb') as stream:
        content = stream.read(MAX_AUDIO_BYTES + 1)
    if not content or len(content) > MAX_AUDIO_BYTES:
        raise ValueError('Choose a non-empty audio file no larger than 25 MB.')
    stem = re.sub(r'[^a-zA-Z0-9_-]+', '_', source.stem).strip('_-')[:40] or 'audio'
    digest = hashlib.sha256(content).hexdigest()[:24]
    name = f'{digest}_{stem}{suffix}'
    directory.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(dir=directory, delete=False) as stream:
            temporary = Path(stream.name)
            stream.write(content)
        os.replace(temporary, directory / name)
    finally:
        if temporary is not None:
            with suppress(OSError):
                temporary.unlink(missing_ok=True)
    return f'custom:{name}'


def display_sound(sound: str) -> str:
    if sound.startswith('custom:'):
        return 'Custom: ' + sound.split('_', 1)[1]
    return sound
