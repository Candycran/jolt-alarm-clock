from datetime import time

import pytest

from jolt.custom_audio import display_sound, import_audio
from jolt.models import Alarm, is_custom_sound


def test_import_copies_and_sanitizes(tmp_path):
    source = tmp_path / 'My sound!.WAV'
    source.write_bytes(b'audio test data')
    folder = tmp_path / 'sounds'
    sound = import_audio(source, folder)
    assert is_custom_sound(sound)
    assert display_sound(sound) == 'Custom: My_sound.wav'
    source.unlink()
    assert (folder / sound.removeprefix('custom:')).read_bytes() == b'audio test data'


def test_same_file_import_is_idempotent(tmp_path):
    source = tmp_path / 'tone.mp3'
    source.write_bytes(b'example')
    folder = tmp_path / 'sounds'
    assert import_audio(source, folder) == import_audio(source, folder)
    assert len(list(folder.iterdir())) == 1


@pytest.mark.parametrize('name', ['tone.exe', 'tone.txt', 'tone.wav'])
def test_invalid_or_empty_audio_rejected(tmp_path, name):
    source = tmp_path / name
    source.touch()
    with pytest.raises(ValueError):
        import_audio(source, tmp_path / 'sounds')


def test_size_limit(tmp_path, monkeypatch):
    source = tmp_path / 'tone.ogg'
    source.write_bytes(b'12345')
    monkeypatch.setattr('jolt.custom_audio.MAX_AUDIO_BYTES', 4)
    with pytest.raises(ValueError):
        import_audio(source, tmp_path / 'sounds')


@pytest.mark.parametrize('sound', ['custom:../../evil.wav', 'custom:C:\\evil.wav', 'custom:bad.mp3'])
def test_unmanaged_sound_paths_rejected(sound):
    with pytest.raises(ValueError):
        Alarm(time(8), sound=sound)
