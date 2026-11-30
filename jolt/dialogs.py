"""Alarm editor and ringing windows."""
from datetime import datetime, timedelta
from tkinter import StringVar

import customtkinter as ctk
from PIL import Image, ImageSequence

from .audio import AudioError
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


class AlarmDialog(ctk.CTkToplevel):
    def __init__(self, app, alarm=None):
        super().__init__(app, fg_color=BG)
        self.app = app
        self.title('Jolt | Edit alarm' if alarm else 'Jolt | Create alarm')
        self.geometry('460x450')
        self.minsize(440, 440)
        self.transient(app)
        self.protocol('WM_DELETE_WINDOW', self.cancel)
        self.bind('<Escape>', lambda _: self.cancel())
        default = alarm.at if alarm else (datetime.now() + timedelta(minutes=1)).time()
        body = ctk.CTkFrame(self, fg_color=BG)
        body.pack(fill='both', expand=True, padx=24, pady=20)
        label(body, 'Edit Alarm' if alarm else 'Create Alarm', 24, bold=True).pack(anchor='w')
        label(body, 'Alarm time', 14, MUTED).pack(anchor='w', pady=(16, 4))
        row = ctk.CTkFrame(body, fg_color='transparent')
        row.pack(fill='x')
        self.parts = []
        for index, (value, name) in enumerate(zip(default.strftime('%I:%M:%S').split(':'), ('Hour', 'Minute', 'Second'))):
            column = ctk.CTkFrame(row, fg_color='transparent')
            column.pack(side='left', padx=(0, 6))
            var = StringVar(value=value)
            self.parts.append(var)
            button(column, '', lambda i=index: self.step(i, 1), width=66, height=22,
                   image=icon('keyboard_arrow_up', size=16)).pack()
            ctk.CTkEntry(column, textvariable=var, width=66, height=42, justify='center',
                         fg_color=SURFACE, border_color=BORDER, font=font(23, True, True)).pack(pady=3)
            button(column, '', lambda i=index: self.step(i, -1), width=66, height=22,
                   image=icon('keyboard_arrow_down', size=16)).pack()
            label(column, name, 11, MUTED).pack()
            if index < 2:
                label(row, ':', 22, MUTED, mono=True).pack(side='left', padx=(0, 6))
        self.period = StringVar(value=default.strftime('%p'))
        period_box = ctk.CTkFrame(row, fg_color='transparent')
        period_box.pack(side='left', padx=(4, 0))
        self.period_buttons = {}
        for value in ('AM', 'PM'):
            control = button(period_box, value, lambda v=value: self.select_period(v), width=48, height=32)
            control.pack(pady=2)
            self.period_buttons[value] = control
        self.select_period(self.period.get())
        label(body, 'Alarm label', 14, MUTED).pack(anchor='w', pady=(12, 4))
        self.name = ctk.CTkEntry(body, placeholder_text='e.g. Morning routine', fg_color=SURFACE,
                                 border_color=BORDER, font=font(), height=34)
        self.name.pack(fill='x')
        if alarm:
            self.name.insert(0, alarm.label)
        label(body, 'Alarm sound', 14, MUTED).pack(anchor='w', pady=(12, 4))
        sounds = ctk.CTkFrame(body, fg_color='transparent')
        sounds.pack(fill='x')
        self.sound = ctk.CTkComboBox(sounds, values=list(SOUNDS), state='readonly',
                                    fg_color=SURFACE, border_color=BORDER, font=font())
        self.sound.set(alarm.sound if alarm else 'Classic Bell')
        self.sound.pack(side='left', fill='x', expand=True, padx=(0, 8))
        button(sounds, 'Preview', self.preview, width=95, image=icon('volume_up')).pack(side='right')
        self.error = label(body, '', 12, DANGER, wraplength=400)
        self.error.pack(anchor='w', pady=(4, 0))
        actions = ctk.CTkFrame(body, fg_color='transparent')
        actions.pack(side='bottom', fill='x', pady=(5, 0))
        button(actions, 'Cancel', self.cancel, width=100).pack(side='left')
        button(actions, 'Save Alarm', self.save, primary=True, width=140).pack(side='right')
        self.focus_job = self.after(80, self.focus_dialog)

    def focus_dialog(self):
        self.focus_job = None
        self.grab_set()
        self.focus_force()

    def select_period(self, period):
        self.period.set(period)
        for value, control in self.period_buttons.items():
            selected = value == period
            control.configure(fg_color=YELLOW if selected else SURFACE,
                              text_color=BG if selected else '#FFFFFF',
                              hover_color='#EEC200' if selected else BORDER)

    def step(self, index, amount):
        low, high = (1, 12) if index == 0 else (0, 59)
        try:
            current = int(self.parts[index].get())
        except ValueError:
            current = low
        self.parts[index].set(f'{(current - low + amount) % (high - low + 1) + low:02d}')

    def preview(self):
        try:
            self.app.audio.play(self.sound.get())
            self.error.configure(text='')
        except AudioError as exc:
            self.error.configure(text=f'Audio unavailable: {exc}')

    def save(self):
        try:
            at = parse_time(*(part.get() for part in self.parts), self.period.get())
            alarm = Alarm(at, self.name.get().strip() or 'Alarm', self.sound.get())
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
        self.attributes('-topmost', True)
        self.protocol('WM_DELETE_WINDOW', lambda: app.finish_ring(False))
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
        actions = ctk.CTkFrame(self, fg_color='transparent')
        actions.pack(side='bottom', fill='x', padx=24, pady=22)
        button(actions, 'Snooze 5 min', lambda: app.finish_ring(True), color=ORANGE, height=44,
               image=icon('snooze', 'dark')).pack(side='left', fill='x', expand=True, padx=(0, 6))
        button(actions, 'Dismiss', lambda: app.finish_ring(False), primary=True, height=44,
               image=icon('alarm_off', 'dark')).pack(side='left', fill='x', expand=True, padx=(6, 0))
        self.grab_job = self.after(80, self.take_grab)
        self.focus_force()
        if self.frames:
            self.animate()

    def take_grab(self):
        self.grab_job = None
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
