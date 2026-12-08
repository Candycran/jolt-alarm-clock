"""One audio channel for previews and ringing; no worker threads."""
import pygame

from .custom_audio import custom_directory
from .models import SOUNDS, is_custom_sound
from .theme import ASSETS


class AudioError(RuntimeError):
    """An alarm sound could not be played."""


class Audio:
    def play(self, sound: str, *, loop=False) -> None:
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init()
            if is_custom_sound(sound):
                path = custom_directory() / sound.removeprefix('custom:')
            else:
                path = ASSETS / 'sounds' / SOUNDS[sound]
            pygame.mixer.music.load(str(path))
            pygame.mixer.music.play(-1 if loop else 0)
        except (pygame.error, OSError, KeyError) as exc:
            raise AudioError(str(exc)) from exc

    def stop(self) -> None:
        if pygame.mixer.get_init():
            pygame.mixer.music.stop()

    def close(self) -> None:
        self.stop()
        if pygame.mixer.get_init():
            pygame.mixer.quit()
