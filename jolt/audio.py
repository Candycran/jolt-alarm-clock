"""One audio channel for previews and ringing; no worker threads."""
import pygame

from .models import SOUNDS
from .theme import ASSETS


class AudioError(RuntimeError):
    """An alarm sound could not be played."""


class Audio:
    def play(self, sound: str, *, loop=False) -> None:
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init()
            pygame.mixer.music.load(str(ASSETS / 'sounds' / SOUNDS[sound]))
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
