"""Alarm editor and ringing windows."""
import logging
from datetime import datetime, timedelta
from pathlib import Path
from tkinter import StringVar, TclError, filedialog

import customtkinter as ctk
from PIL import Image, ImageSequence

from .audio import AudioError
from .custom_audio import custom_directory, display_sound, import_audio
from .models import SOUNDS, Alarm, parse_time
from .theme import (
    ASSETS,
    BG,
    BORDER,
    DANGER,
    MUTED,
    ORANGE,
    SURFACE,
    YELLOW,
    button,
    font,
    icon,
    image,
    label,
)

logger = logging.getLogger(__name__)


def set_dialog_icon(window):
    """Use the same Windows icon as the main application."""
    try:
        window.iconbitmap(str(ASSETS / 'icons/jolt.ico'))
    except TclError:
        logger.warning('Dialog icon unavailable')


class AlarmDialog(ctk.CTkToplevel):
    def __init__(self, app, alarm=None):
        super().__init__(app, fg_color=BG)
        self.app = app
        self.title('Jolt | Edit alarm' if alarm else 'Jolt | Create alarm')
        self.geometry('450x520')
        self.minsize(410, 370)
        self.transient(app)
        set_dialog_icon(self)
        self.protocol('WM_DELETE_WINDOW', self.cancel)
        self.bind('<Escape>', lambda _: self.cancel())
        default = alarm.at if alarm else (datetime.now() + timedelta(minutes=1)).time()

        # Keep header and footer outside the scrollable form so both stay visible.
        card = ctk.CTkFrame(self, fg_color=SURFACE, corner_radius=12,
                            border_width=1, border_color=BORDER)
        card.pack(fill='both', expand=True, padx=12, pady=12)
        card.grid_columnconfigure(0, weight=1)
        card.grid_rowconfigure(2, weight=1)
        header = ctk.CTkFrame(card, fg_color='transparent')
        header.grid(row=0, column=0, sticky='ew', padx=18, pady=(14, 10))
        label(header, 'Edit Alarm' if alarm else 'Create Alarm', 16, bold=True,
              image=icon('alarm_add', 'yellow', 18), compound='left').pack(side='left')
        close_button = ctk.CTkButton(
            header, text='', image=icon('close', 'muted', 16), command=self.cancel,
            width=26, height=26, fg_color='transparent', hover_color=BORDER,
        )
        close_button.pack(side='right')
        ctk.CTkFrame(card, height=1, fg_color=BORDER, corner_radius=0).grid(
            row=1, column=0, sticky='ew', padx=18)

        footer = ctk.CTkFrame(card, fg_color='transparent')
        footer.grid(row=3, column=0, sticky='ew', padx=18, pady=(6, 16))
        ctk.CTkFrame(footer, height=1, fg_color=BORDER, corner_radius=0).pack(fill='x')
        self.error = label(footer, '', 11, DANGER, height=16, wraplength=320, justify='left')
        actions = ctk.CTkFrame(footer, fg_color='transparent')
        self.error.pack(fill='x', anchor='w', pady=(2, 0))
        actions.pack(fill='x', pady=(4, 0))
        button(actions, 'Save Alarm', self.save, primary=True, width=108, height=36).pack(side='right')
        button(actions, 'Cancel', self.cancel, width=70, height=36, color=None).pack(side='right', padx=(0, 10))
        # The neutral button has a black surface, like the Stitch reference.
        actions.winfo_children()[-1].configure(fg_color=BG, hover_color=BORDER)

        body = ctk.CTkScrollableFrame(card, fg_color=SURFACE, corner_radius=0,
                                      scrollbar_button_color=BORDER,
                                      scrollbar_button_hover_color=MUTED)
        body.grid(row=2, column=0, sticky='nsew', padx=(18, 10), pady=(10, 0))
        label(body, 'ALARM TIME', 11, MUTED, height=18).pack(anchor='w', pady=(0, 5))
        panel = ctk.CTkFrame(body, fg_color=BG, corner_radius=8,
                             border_width=1, border_color=BORDER)
        panel.pack(fill='x')
        row = ctk.CTkFrame(panel, fg_color='transparent')
        row.pack(fill='x', padx=12, pady=12)
        self.parts = []
        for index, value in enumerate(default.strftime('%I:%M:%S').split(':')):
            column = ctk.CTkFrame(row, fg_color='transparent')
            column.pack(side='left')
            var = StringVar(value=value)
            self.parts.append(var)
            for direction in (1, -1):
                if direction == -1:
                    ctk.CTkEntry(
                        column, textvariable=var, width=49, height=42, justify='center',
                        fg_color=SURFACE, border_color=BORDER, border_width=1,
                        text_color=MUTED if index == 2 else '#FFFFFF',
                        font=font(26, True, True),
                    ).pack(pady=2)
                ctk.CTkButton(
                    column, text='', command=lambda i=index, d=direction: self.step(i, d),
                    width=49, height=20, fg_color='transparent', hover_color=SURFACE,
                    image=icon('keyboard_arrow_up' if direction == 1 else 'keyboard_arrow_down',
                               'muted', 14),
                ).pack()
            if index < 2:
                label(row, ':', 24, MUTED, mono=True).pack(side='left', padx=4)
        self.period = StringVar(value=default.strftime('%p'))
        period_box = ctk.CTkFrame(row, fg_color='transparent')
        period_box.pack(side='right', padx=(6, 0))
        self.period_buttons = {}
        for value in ('AM', 'PM'):
            control = button(period_box, value, lambda v=value: self.select_period(v), width=42, height=28)
            control.configure(font=font(12, True, True), corner_radius=6)
            control.pack(pady=3)
            self.period_buttons[value] = control
        self.select_period(self.period.get())

        label(body, 'ALARM LABEL', 11, MUTED, height=18).pack(anchor='w', pady=(12, 4))
        self.name = ctk.CTkEntry(body, placeholder_text='e.g. Morning Standup', fg_color=BG,
                                 border_color=BORDER, border_width=1, font=font(13), height=32)
        self.name.pack(fill='x')
        if alarm:
            self.name.insert(0, alarm.label)

        label(body, 'REPEAT DAYS', 11, MUTED, height=18).pack(anchor='w', pady=(12, 4))
        days = ctk.CTkFrame(body, fg_color='transparent')
        days.pack(fill='x')
        self.repeat_days = set(alarm.repeat_days if alarm else ())
        self.day_buttons = []
        for i, name in enumerate(('Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun')):
            days.grid_columnconfigure(i, weight=1, uniform='weekday')
            control = ctk.CTkButton(
                days, text=name, width=1, height=28, corner_radius=6,
                border_width=1, border_color=BORDER, font=font(11),
                command=lambda day=i: self.toggle_day(day),
            )
            control.grid(row=0, column=i, sticky='ew', padx=(0, 4 if i < 6 else 0))
            self.day_buttons.append(control)
        self.update_days()

        label(body, 'ALARM SOUND', 11, MUTED, height=18).pack(anchor='w', pady=(12, 4))
        sounds = ctk.CTkFrame(body, fg_color='transparent')
        sounds.pack(fill='x', pady=(0, 4))
        self.selected_sound = alarm.sound if alarm else 'Classic Bell'
        self.sound_options = {name: name for name in SOUNDS}
        if self.selected_sound not in SOUNDS:
            self.sound_options[display_sound(self.selected_sound)] = self.selected_sound
        self.sound = ctk.CTkComboBox(sounds, values=[*self.sound_options, 'Browse audio...'],
                                    command=self.choose_sound, state='readonly',
                                    width=120, height=32, fg_color=BG, border_color=BORDER,
                                    border_width=1, button_color=BG, button_hover_color=BORDER,
                                    dropdown_fg_color=SURFACE, font=font(13))
        self.sound.set(display_sound(self.selected_sound))
        self.sound.pack(side='left', fill='x', expand=True, padx=(0, 8))
        preview = button(sounds, 'Preview', self.preview, width=88, height=32,
                         image=icon('volume_up', 'yellow', 16))
        preview.configure(fg_color=BG, hover_color=BORDER, font=font(12, True))
        preview.pack(side='right')
        self.focus_job = self.after(80, self.focus_dialog)

    def focus_dialog(self):
        self.focus_job = None
        set_dialog_icon(self)
        self.grab_set()
        self.focus_force()

    def select_period(self, period):
        self.period.set(period)
        for value, control in self.period_buttons.items():
            selected = value == period
            control.configure(fg_color=YELLOW if selected else SURFACE,
                              text_color=BG if selected else MUTED,
                              hover_color='#EEC200' if selected else BORDER)

    def toggle_day(self, day):
        if day in self.repeat_days:
            self.repeat_days.remove(day)
        else:
            self.repeat_days.add(day)
        self.update_days()

    def update_days(self):
        for day, control in enumerate(self.day_buttons):
            selected = day in self.repeat_days
            control.configure(fg_color=YELLOW if selected else BG,
                              text_color=BG if selected else MUTED,
                              hover_color='#EEC200' if selected else BORDER)

    def step(self, index, amount):
        low, high = (1, 12) if index == 0 else (0, 59)
        try:
            current = int(self.parts[index].get())
        except ValueError:
            current = low
        self.parts[index].set(f'{(current - low + amount) % (high - low + 1) + low:02d}')

    def choose_sound(self, selection):
        if selection != 'Browse audio...':
            self.selected_sound = self.sound_options[selection]
            return
        path = filedialog.askopenfilename(
            parent=self, title='Choose an alarm sound',
            filetypes=[('Audio files', '*.wav *.mp3 *.ogg')],
        )
        if not self.winfo_exists():
            return
        if path:
            self.app.audio.stop()
            try:
                sound = import_audio(Path(path), custom_directory())
                self.app.audio.play(sound)
            except (OSError, ValueError, AudioError) as exc:
                self.error.configure(text=f'Cannot use sound: {exc}')
            else:
                self.app.audio.stop()
                self.selected_sound = sound
                self.sound_options[display_sound(sound)] = sound
                self.sound.configure(values=[*self.sound_options, 'Browse audio...'])
                self.error.configure(text='')
        self.sound.set(display_sound(self.selected_sound))

    def preview(self):
        try:
            self.app.audio.play(self.selected_sound)
            self.error.configure(text='')
        except AudioError as exc:
            self.error.configure(text=f'Audio unavailable: {exc}')

    def save(self):
        try:
            at = parse_time(*(part.get() for part in self.parts), self.period.get())
            alarm = Alarm(at, self.name.get().strip() or 'Alarm', self.selected_sound,
                          tuple(sorted(self.repeat_days)))
        except ValueError as exc:
            self.error.configure(text=str(exc))
            return
        self.cancel()
        self.app.save_alarm(alarm)

    def cancel(self):
        if self.focus_job is not None:
            self.after_cancel(self.focus_job)
            self.focus_job = None
        self.app.audio.stop()
        self.app.editor = None
        self.destroy()


class RingingDialog(ctk.CTkToplevel):
    def __init__(self, app, alarm, due, audio_error=''):
        super().__init__(app, fg_color=BG)
        self.app = app
        self.title('Jolt | Alarm ringing')
        self.geometry('400x440')
        self.resizable(False, False)
        self.transient(app)
        set_dialog_icon(self)
        self.attributes('-topmost', True)
        self.protocol('WM_DELETE_WINDOW', lambda: app.finish_ring(False))
        actions = ctk.CTkFrame(self, fg_color='transparent')
        actions.pack(side='bottom', fill='x', padx=24, pady=22)
        button(actions, 'Snooze 5 min', lambda: app.finish_ring(True), color=ORANGE, height=44,
               image=icon('snooze', 'dark')).pack(side='left', fill='x', expand=True, padx=(0, 6))
        button(actions, 'Dismiss', lambda: app.finish_ring(False), primary=True, height=44,
               image=icon('alarm_off', 'dark')).pack(side='left', fill='x', expand=True, padx=(6, 0))
        label(self, 'ALARM RINGING', 15, YELLOW, True).pack(pady=(22, 8))
        self.frames = []
        self.frame_index = 0
        self.animation_job = None
        try:
            with Image.open(ASSETS / 'images/jolt_ringing.gif') as gif:
                for frame in ImageSequence.Iterator(gif):
                    duration = max(20, frame.info.get('duration', 50))
                    self.frames.append((ctk.CTkImage(light_image=frame.convert('RGBA'), size=(180, 180)), duration))
        except (OSError, ValueError):
            self.frames.clear()
        self.mascot = label(self, image=self.frames[0][0] if self.frames else image('images/jolt_mascot.png', (180, 180)))
        self.mascot.pack(pady=4)
        label(self, due.strftime('%I:%M:%S %p'), 32, bold=True, mono=True).pack()
        label(self, alarm.label, 17, MUTED, wraplength=340).pack(pady=(4, 10))
        if audio_error:
            label(self, audio_error, 12, DANGER, wraplength=350).pack()
        self.grab_job = self.after(80, self.take_grab)
        self.focus_force()
        if self.frames:
            self.animate()

    def take_grab(self):
        self.grab_job = None
        set_dialog_icon(self)
        self.grab_set()

    def animate(self):
        frame, duration = self.frames[self.frame_index]
        self.mascot.configure(image=frame)
        self.frame_index = (self.frame_index + 1) % len(self.frames)
        self.animation_job = self.after(duration, self.animate)

    def destroy(self):
        if self.grab_job is not None:
            self.after_cancel(self.grab_job)
            self.grab_job = None
        if self.animation_job is not None:
            self.after_cancel(self.animation_job)
            self.animation_job = None
        super().destroy()
