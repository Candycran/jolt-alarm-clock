"""Application controller and compact Stitch-inspired home screen."""
import logging
from datetime import datetime
from tkinter import TclError, messagebox

import customtkinter as ctk

from .audio import Audio, AudioError
from .dialogs import AlarmDialog, RingingDialog
from .scheduler import State
from .storage import AlarmStorage, StorageError, data_directory
from .theme import (
    ASSETS,
    BG,
    BORDER,
    MUTED,
    SURFACE,
    WHITE,
    YELLOW,
    button,
    font,
    icon,
    image,
    label,
    load_fonts,
)

logger = logging.getLogger(__name__)
DAYS = ('Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun')


class Jolt(ctk.CTk):
    def __init__(self):
        super().__init__(fg_color=BG)
        self.title('Jolt')
        self.geometry('640x560')
        self.minsize(560, 450)
        try:
            self.iconbitmap(str(ASSETS / 'icons/jolt.ico'))
        except TclError:
            logger.warning('Window icon unavailable')
        self.storage = AlarmStorage(data_directory() / 'alarms.json')
        self.book, warning = self.storage.load(datetime.now())
        self.audio = Audio()
        self.editor = None
        self.edit_id = None
        self.ringing = None
        self.tick_job = None
        self.protocol('WM_DELETE_WINDOW', self.close)
        self.build_home()
        self.refresh_alarm()
        self.tick()
        if warning:
            logger.warning('%s', warning)
            messagebox.showwarning('Jolt storage', warning, parent=self)
        self.persist()

    def persist(self):
        try:
            self.storage.save(self.book)
        except StorageError as exc:
            logger.warning('%s', exc)
            self.storage_status.configure(text='Changes could not be saved. Keep Jolt open.')
            return False
        else:
            self.storage_status.configure(text='Keep Jolt open and your PC awake for alarms to ring.')
            return True

    def build_home(self):
        body = ctk.CTkFrame(self, fg_color=BG)
        body.pack(fill='both', expand=True, padx=24, pady=20)
        header = ctk.CTkFrame(body, fg_color='transparent')
        header.pack(fill='x')
        label(header, image=image('images/jolt_mascot.png', (36, 36))).pack(side='left', padx=(0, 10))
        label(header, 'JOLT', 24, WHITE, True).pack(side='left')
        self.add = button(header, 'Add Alarm', self.open_editor, primary=True,
                          width=120, height=34, image=icon('add', 'dark', 16))
        self.add.configure(font=font(13, True))
        self.add.pack(side='right')

        clock_area = ctk.CTkFrame(body, fg_color='transparent')
        clock_area.pack(fill='x', pady=(19, 18))
        clock_row = ctk.CTkFrame(clock_area, fg_color='transparent')
        clock_row.pack()
        self.clock = label(clock_row, '', 56, bold=True, mono=True, height=64)
        self.clock.pack(side='left')
        self.period = label(clock_row, '', 18, YELLOW, True, True)
        self.period.pack(side='left', padx=(8, 0))
        self.date = label(clock_area, '', 13, MUTED, height=20)
        self.date.pack()

        next_card = ctk.CTkFrame(body, fg_color=SURFACE, border_width=1,
                                 border_color=BORDER, corner_radius=12)
        next_card.pack(fill='x')
        label(next_card, image=icon('alarm', 'yellow', 20)).pack(side='left', padx=(16, 10), pady=12)
        left = ctk.CTkFrame(next_card, fg_color='transparent')
        left.pack(side='left', fill='x', expand=True, pady=9)
        label(left, 'NEXT ALARM', 11, MUTED, height=16).pack(anchor='w')
        self.next_label = label(left, 'No upcoming alarm', 14, bold=True, height=20)
        self.next_label.pack(anchor='w')
        right = ctk.CTkFrame(next_card, fg_color='transparent')
        right.pack(side='right', padx=(8, 12), pady=9)
        self.next_time = label(right, '--:--', 18, YELLOW, True, True, height=24)
        self.next_time.pack(side='left')
        self.countdown = label(right, '', 11, MUTED, mono=True, height=20)
        self.countdown.pack(side='left', padx=(8, 0))

        title = ctk.CTkFrame(body, fg_color='transparent')
        title.pack(fill='x', pady=(18, 6))
        label(title, 'SCHEDULED ALARMS', 12, MUTED, True, height=18).pack(side='left')
        self.total = label(title, '0 total', 12, MUTED, mono=True, height=18)
        self.total.pack(side='right')
        self.storage_status = label(body, 'Keep Jolt open and your PC awake for alarms to ring.',
                                    11, MUTED, height=18)
        self.storage_status.pack(side='bottom', pady=(8, 0))
        self.alarm_area = ctk.CTkScrollableFrame(
            body, fg_color=BG, corner_radius=0,
            scrollbar_button_color=BORDER, scrollbar_button_hover_color=MUTED,
        )
        self.alarm_area.pack(fill='both', expand=True)

    def refresh_alarm(self):
        for child in self.alarm_area.winfo_children():
            child.destroy()
        self.total.configure(text=f'{len(self.book.entries)} total')
        self.add.configure(state='normal' if self.ringing is None else 'disabled')
        if not self.book.entries:
            empty = ctk.CTkFrame(self.alarm_area, fg_color=SURFACE, border_width=1,
                                 border_color=BORDER, corner_radius=12)
            empty.pack(fill='x')
            label(empty, image=icon('alarm_off', 'muted', 28)).pack(pady=(14, 0))
            label(empty, 'No alarms set', 16, bold=True).pack()
            label(empty, 'Add an alarm to get a jolt right on schedule.', 13, MUTED).pack(pady=(0, 6))
            button(empty, 'Add Alarm', self.open_editor, primary=True, width=120).pack(pady=(0, 12))
            return
        for key, scheduler in self.book.entries.items():
            self.build_alarm_card(key, scheduler)

    def build_alarm_card(self, key, scheduler):
        alarm = scheduler.alarm
        enabled = scheduler.state is not State.DISABLED
        color = WHITE if enabled else MUTED
        card = ctk.CTkFrame(self.alarm_area, fg_color=SURFACE, border_width=1,
                            border_color=BORDER, corner_radius=12)
        card.pack(fill='x', pady=(0, 8))
        controls = ctk.CTkFrame(card, fg_color='transparent')
        controls.pack(side='right', padx=(4, 12))
        switch = ctk.CTkSwitch(
            controls, text='', width=44, height=24, switch_width=44, switch_height=22,
            fg_color=BORDER, progress_color=YELLOW,
            button_color=BG if enabled else MUTED, button_hover_color=BG if enabled else MUTED,
            command=lambda: self.toggle_alarm(key),
        )
        switch.pack(side='left', padx=(0, 6))
        if enabled:
            switch.select()
        if self.ringing is not None:
            switch.configure(state='disabled')
        for name, command in (('edit', lambda: self.open_editor(key)),
                              ('delete', lambda: self.delete_alarm(key))):
            control = ctk.CTkButton(controls, text='', command=command, width=30, height=30,
                                    fg_color='transparent', hover_color=BORDER,
                                    image=icon(name, 'muted', 18), corner_radius=6)
            control.pack(side='left', padx=1)
            if self.ringing is not None:
                control.configure(state='disabled')

        left = ctk.CTkFrame(card, fg_color='transparent')
        left.pack(side='left', fill='x', expand=True, padx=(14, 4), pady=9)
        line = ctk.CTkFrame(left, fg_color='transparent')
        line.pack(fill='x')
        label(line, alarm.at.strftime('%I:%M:%S'), 20, color, True, True, height=26).pack(side='left')
        label(line, alarm.at.strftime('%p'), 12, MUTED, mono=True, height=20).pack(side='left', padx=(5, 8))
        label(line, alarm.label, 13, color, wraplength=160, justify='left', height=20).pack(side='left')
        days = ' '.join(DAYS[d] for d in alarm.repeat_days) or 'One-time alarm'
        if scheduler.state is State.RINGING:
            days = 'Ringing now'
        label(left, days, 12, YELLOW if enabled else MUTED, height=18).pack(anchor='w')

    def open_editor(self, key=None):
        if self.editor is not None:
            self.editor.focus_force()
        elif self.ringing is None:
            self.edit_id = key
            alarm = self.book.entries[key].alarm if key is not None else None
            self.editor = AlarmDialog(self, alarm)

    def save_alarm(self, alarm):
        now = datetime.now()
        if self.edit_id is None:
            self.book.add(alarm, now)
        else:
            self.book.edit(self.edit_id, alarm, now)
        self.edit_id = None
        self.persist()
        self.refresh_alarm()

    def toggle_alarm(self, key):
        if self.ringing is None:
            self.book.toggle(key, datetime.now())
            self.persist()
            self.refresh_alarm()

    def delete_alarm(self, key):
        if self.ringing is not None:
            return
        if messagebox.askyesno('Delete alarm', 'Delete this alarm?', parent=self) and self.ringing is None:
            self.book.remove(key)
            self.persist()
            self.refresh_alarm()

    def tick(self):
        now = datetime.now()
        self.clock.configure(text=now.strftime('%I:%M:%S'))
        self.period.configure(text=now.strftime('%p'))
        self.date.configure(text=now.strftime('%A, %B %d, %Y'))
        scheduler = self.book.poll(now)
        if scheduler is not None:
            self.start_ring(scheduler)
        upcoming = self.book.upcoming()
        if self.book.ringing_id is not None:
            self.next_label.configure(text='Alarm ringing')
            self.next_time.configure(text='--:--')
            self.countdown.configure(text='')
        elif upcoming is not None:
            _, entry = upcoming
            h, rest = divmod(entry.remaining_seconds(now), 3600)
            m, s = divmod(rest, 60)
            name = entry.alarm.label
            self.next_label.configure(text=name if len(name) <= 24 else name[:23] + '…')
            self.next_time.configure(text=entry.due.strftime('%I:%M:%S %p'))
            self.countdown.configure(text=f'in {h}h {m:02d}m' if h else f'in {m}m {s:02d}s')
        else:
            self.next_label.configure(text='No upcoming alarm')
            self.next_time.configure(text='--:--')
            self.countdown.configure(text='')
        self.tick_job = self.after(200, self.tick)

    def start_ring(self, scheduler):
        if self.editor is not None:
            self.editor.cancel()
        self.edit_id = None
        error = ''
        try:
            self.audio.play(scheduler.alarm.sound, loop=True)
        except AudioError:
            logger.exception('Alarm audio failed')
            error = 'Selected sound unavailable; using Classic Bell.'
            try:
                self.audio.play('Classic Bell', loop=True)
            except AudioError:
                logger.exception('Fallback audio failed')
                error = 'Audio unavailable. Check your sound device.'
                self.bell()
        self.ringing = RingingDialog(self, scheduler.alarm, scheduler.due, error)
        self.refresh_alarm()

    def finish_ring(self, snooze):
        self.audio.stop()
        if self.ringing is not None:
            self.ringing.destroy()
            self.ringing = None
        self.book.finish(datetime.now(), snooze=snooze)
        self.persist()
        self.refresh_alarm()

    def close(self):
        if (
            any(entry.state is not State.DISABLED for entry in self.book.entries.values())
            and not messagebox.askyesno('Exit Jolt', 'Alarms are saved but will not ring while Jolt is closed. Exit?', parent=self)
        ):
            return
        if not self.persist() and not messagebox.askyesno(
            'Unsaved alarms', 'Changes could not be saved. Exit anyway?', parent=self,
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
