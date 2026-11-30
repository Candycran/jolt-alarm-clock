"""Shared theme and portable resource paths."""
import ctypes
import logging
import sys
from pathlib import Path

import customtkinter as ctk
from PIL import Image

logger = logging.getLogger(__name__)

ROOT = Path(getattr(sys, '_MEIPASS', Path(__file__).resolve().parents[1]))
ASSETS = ROOT / 'assets'
BG = '#09090B'
SURFACE = '#18181B'
BORDER = '#27272A'
YELLOW = '#FACC15'
WHITE = '#FFFFFF'
MUTED = '#A1A1AA'
ORANGE = '#F97316'
DANGER = '#FF5449'


def load_fonts() -> None:
    if sys.platform == 'win32':
        for path in (ASSETS / 'fonts').glob('*/*.ttf'):
            if not ctypes.windll.gdi32.AddFontResourceExW(str(path), 0x10, 0):
                logger.warning('Unable to register font: %s', path.name)


def font(size=14, bold=False, mono=False):
    return ctk.CTkFont(family='JetBrains Mono' if mono else 'Chakra Petch',
                       size=size, weight='bold' if bold else 'normal')


def image(path, size):
    with Image.open(ASSETS / path) as source:
        return ctk.CTkImage(light_image=source.convert('RGBA'), size=size)


def icon(name, color='white', size=18):
    return image(f'icons/interface/{color}/{name}.png', (size, size))


def label(parent, text='', size=14, color=WHITE, bold=False, mono=False, **kwargs):
    return ctk.CTkLabel(parent, text=text, font=font(size, bold, mono), text_color=color, **kwargs)


def button(parent, text, command, primary=False, color=None, **kwargs):
    fg = color or (YELLOW if primary else SURFACE)
    return ctk.CTkButton(parent, text=text, command=command, font=font(14, True),
                         fg_color=fg, hover_color='#EEC200' if primary else BORDER if not color else '#EC6A06',
                         text_color=BG if primary or color else WHITE, corner_radius=8, **kwargs)
