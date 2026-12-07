import tkinter as tk

import utils

MIN_VALUE = 1
MAX_VALUE = 100
PAGE_STEP = 10
THUMB_SIZE = 0.1


class _ScrollDialog:
    def __init__(self, parent):
        self.result = None
        self.value = MIN_VALUE
        self.window = utils.create_dialog(parent, "Робота1", 360, 170)
        self.window.protocol("WM_DELETE_WINDOW", self._on_cancel)
        self.window.bind("<Return>", lambda event: self._on_ok())
        self.window.bind("<Escape>", lambda event: self._on_cancel())

        tk.Label(self.window, text=f"Оберіть число від {MIN_VALUE} до {MAX_VALUE}").pack(pady=(14, 6))
        self.scroll = tk.Scrollbar(self.window, orient=tk.HORIZONTAL, command=self._on_scroll)
        self.scroll.pack(fill=tk.X, padx=20)
        self.label = tk.Label(self.window, font=("Segoe UI", 12, "bold"))
        self.label.pack(pady=6)
        utils.add_buttons(self.window, [("Так", self._on_ok), ("Відміна", self._on_cancel)])
        self._update()

    def _on_scroll(self, action, amount, unit=None):
        if action == tk.MOVETO:
            position = float(amount) / (1 - THUMB_SIZE)
            self.value = MIN_VALUE + round(position * (MAX_VALUE - MIN_VALUE))
        elif action == tk.SCROLL:
            step = 1 if unit == tk.UNITS else PAGE_STEP
            self.value += int(amount) * step
        self.value = max(MIN_VALUE, min(MAX_VALUE, self.value))
        self._update()

    def _update(self):
        first = (self.value - MIN_VALUE) / (MAX_VALUE - MIN_VALUE) * (1 - THUMB_SIZE)
        self.scroll.set(first, first + THUMB_SIZE)
        self.label.config(text=str(self.value))

    def _on_ok(self):
        self.result = self.value
        self.window.destroy()

    def _on_cancel(self):
        self.window.destroy()


def run(parent):
    dialog = _ScrollDialog(parent)
    parent.wait_window(dialog.window)
    return dialog.result
