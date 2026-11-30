"""Application controller and home screen."""
import logging
from datetime import datetime
from tkinter import TclError, messagebox

import customtkinter as ctk

from .audio import Audio, AudioError
from .dialogs import AlarmDialog, RingingDialog
from .scheduler import Scheduler, State
from .theme import (
    ASSETS,
    BG,
    BORDER,
    MUTED,
    SURFACE,
    YELLOW,
    button,
    icon,
    image,
    label,
    load_fonts,
)

logger = logging.getLogger(__name__)


class Jolt(ctk.CTk):
    def __init__(self):
        super().__init__(fg_color=BG)
        self.title('Jolt')
        self.geometry('640x560')
        self.minsize(560, 500)
        try:
            self.iconbitmap(str(ASSETS / 'icons/jolt.ico'))
        except TclError:
            logger.warning('Window icon unavailable')
        self.scheduler = Scheduler()
        self.audio = Audio()
        self.editor = None
        self.ringing = None
        self.tick_job = None
        self.protocol('WM_DELETE_WINDOW', self.close)
        self.build_home()
        self.refresh_alarm()
        self.tick()

    def build_home(self):
        body = ctk.CTkFrame(self, fg_color=BG)
        body.pack(fill='both', expand=True, padx=24, pady=24)
        header = ctk.CTkFrame(body, fg_color='transparent')
        header.pack(fill='x')
        label(header, image=image('images/jolt_mascot.png', (40, 40))).pack(side='left', padx=(0, 10))
        label(header, 'JOLT', 24, YELLOW, True).pack(side='left')
        self.add = button(header, 'Add Alarm', self.open_editor, primary=True, height=38,
                          image=icon('add', 'dark'))
        self.add.pack(side='right')
        self.clock = label(body, '', 56, bold=True, mono=True)
        self.clock.pack(pady=(20, 0))
        self.date = label(body, '', 14, MUTED)
        self.date.pack(pady=(0, 20))
        next_card = ctk.CTkFrame(body, fg_color=SURFACE, border_width=1, border_color=BORDER, corner_radius=12)
        next_card.pack(fill='x')
        left = ctk.CTkFrame(next_card, fg_color='transparent')
        left.pack(side='left', padx=16, pady=12)
        label(left, 'Next Alarm', 12, MUTED, True, image=icon('alarm', 'muted'), compound='left').pack(anchor='w')
        self.next_label = label(left, 'No active alarm', 17, bold=True)
        self.next_label.pack(anchor='w')
        right = ctk.CTkFrame(next_card, fg_color='transparent')
        right.pack(side='right', padx=16, pady=12)
        self.next_time = label(right, '--:--:--', 18, YELLOW, True, True)
        self.next_time.pack(anchor='e')
        self.countdown = label(right, '', 12, MUTED, mono=True)
        self.countdown.pack(anchor='e')
        title = ctk.CTkFrame(body, fg_color='transparent')
        title.pack(fill='x', pady=(20, 8))
        label(title, 'Scheduled Alarms', 18, bold=True).pack(side='left')
        self.total = label(title, '0 total', 12, MUTED)
        self.total.pack(side='right')
        self.alarm_area = ctk.CTkFrame(body, fg_color=BG)
        self.alarm_area.pack(fill='both', expand=True)
        label(body, 'Keep Jolt open and your PC awake for alarms to ring.', 12, MUTED).pack(pady=(12, 0))

    def refresh_alarm(self):
        for child in self.alarm_area.winfo_children():
            child.destroy()
        alarm = self.scheduler.alarm
        self.total.configure(text='1 total' if alarm else '0 total')
        self.add.configure(state='disabled' if alarm else 'normal')
        if not alarm:
            empty = ctk.CTkFrame(self.alarm_area, fg_color=SURFACE, border_width=1, border_color=BORDER, corner_radius=12)
            empty.pack(fill='both', expand=True)
            label(empty, image=icon('alarm_off', 'muted', 28)).pack(pady=(14, 0))
            label(empty, 'No alarms set', 16, bold=True).pack()
            label(empty, 'Add an alarm to get a jolt right on schedule.', 13, MUTED).pack(pady=(0, 6))
            button(empty, 'Add Alarm', self.open_editor, primary=True, width=120).pack(pady=(0, 12))
            return
        card = ctk.CTkFrame(self.alarm_area, fg_color=SURFACE, border_width=1, border_color=BORDER, corner_radius=12)
        card.pack(fill='x')
        left = ctk.CTkFrame(card, fg_color='transparent')
        left.pack(side='left', padx=16, pady=14, fill='x', expand=True)
        label(left, alarm.display_time, 20, bold=True, mono=True).pack(anchor='w')
        label(left, alarm.label, 14, MUTED, wraplength=245, justify='left').pack(anchor='w')
        label(left, 'One-time alarm', 12, MUTED).pack(anchor='w')
        controls = ctk.CTkFrame(card, fg_color='transparent')
        controls.pack(side='right', padx=12)
        switch = ctk.CTkSwitch(controls, text='', width=40, progress_color=YELLOW, button_color='#FFFFFF',
                               button_hover_color='#FFFFFF', command=self.toggle_alarm)
        switch.pack(side='left', padx=4)
        if self.scheduler.state is not State.DISABLED:
            switch.select()
        button(controls, '', self.open_editor, width=32, image=icon('edit', 'muted')).pack(side='left', padx=2)
        button(controls, '', self.delete_alarm, width=32, image=icon('delete', 'danger')).pack(side='left', padx=2)

    def open_editor(self):
        if self.editor is not None:
            self.editor.focus_force()
        elif self.ringing is None:
            self.editor = AlarmDialog(self, self.scheduler.alarm)

    def save_alarm(self, alarm):
        self.scheduler.set_alarm(alarm, datetime.now())
        self.refresh_alarm()

    def toggle_alarm(self):
        if self.scheduler.state is State.DISABLED:
            self.scheduler.enable(datetime.now())
        else:
            self.scheduler.disable()
        self.refresh_alarm()

    def delete_alarm(self):
        if messagebox.askyesno('Delete alarm', 'Delete this alarm?', parent=self) and self.ringing is None:
            self.scheduler.remove()
            self.refresh_alarm()

    def tick(self):
        now = datetime.now()
        self.clock.configure(text=now.strftime('%I:%M:%S %p'))
        self.date.configure(text=now.strftime('%A, %B %d, %Y'))
        if self.scheduler.poll(now):
            self.start_ring()
        remaining = self.scheduler.remaining_seconds(now)
        if remaining is not None:
            h, rest = divmod(remaining, 3600)
            m, s = divmod(rest, 60)
            self.next_label.configure(text=self.scheduler.alarm.label)
            self.next_time.configure(text=self.scheduler.due.strftime('%I:%M:%S %p'))
            self.countdown.configure(text=f'in {h:02d}h {m:02d}m {s:02d}s')
        else:
            ringing = self.scheduler.state is State.RINGING
            self.next_label.configure(text='Alarm ringing' if ringing else 'No active alarm')
            self.next_time.configure(text='--:--:--')
            self.countdown.configure(text='')
        self.tick_job = self.after(200, self.tick)

    def start_ring(self):
        if self.editor is not None:
            self.editor.cancel()
        error = ''
        try:
            self.audio.play(self.scheduler.alarm.sound, loop=True)
        except AudioError as exc:
            logger.exception('Alarm audio failed')
            error = f'Audio unavailable: {exc}'
            self.bell()
        self.ringing = RingingDialog(self, self.scheduler.alarm, self.scheduler.due, error)

    def finish_ring(self, snooze):
        self.audio.stop()
        if self.ringing is not None:
            self.ringing.destroy()
            self.ringing = None
        if snooze:
            self.scheduler.snooze(datetime.now())
        else:
            self.scheduler.disable()
        self.refresh_alarm()

    def close(self):
        if self.scheduler.state is not State.DISABLED and not messagebox.askyesno(
            'Exit Jolt', 'Closing Jolt will stop the active alarm. Exit?', parent=self
        ):
            return
        if self.tick_job is not None:
            self.after_cancel(self.tick_job)
        if self.ringing is not None:
            self.ringing.destroy()
        if self.editor is not None:
            self.editor.cancel()
        self.audio.close()
        self.destroy()


def main():
    logging.basicConfig(level=logging.INFO)
    load_fonts()
    ctk.set_appearance_mode('dark')
    app = Jolt()
    app.mainloop()
