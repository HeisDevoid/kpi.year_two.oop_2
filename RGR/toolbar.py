"""Модуль Toolbar: панель кнопок з іконками під меню та підказки (tooltips) до кнопок."""
import os
import tkinter as tk

ICON_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "icons")
ACTIVE_COLOR = "#cfe3f7"


class Tooltip:
    DELAY = 500

    def __init__(self, widget, text):
        self.widget = widget
        self.text = text
        self.window = None
        self._job = None
        widget.bind("<Enter>", self._schedule, add="+")
        widget.bind("<Leave>", self.hide, add="+")
        widget.bind("<ButtonPress>", self.hide, add="+")

    def _schedule(self, event=None):
        self.hide()
        self._job = self.widget.after(self.DELAY, self.show)

    def show(self):
        self._job = None
        if self.window:
            return
        x = self.widget.winfo_rootx() + 4
        y = self.widget.winfo_rooty() + self.widget.winfo_height() + 4
        self.window = tk.Toplevel(self.widget)
        self.window.wm_overrideredirect(True)
        self.window.geometry(f"+{x}+{y}")
        tk.Label(self.window, text=self.text, bg="#ffffe1", relief=tk.SOLID, bd=1, padx=5, pady=1).pack()

    def hide(self, event=None):
        if self._job:
            self.widget.after_cancel(self._job)
            self._job = None
        if self.window:
            self.window.destroy()
            self.window = None


class Toolbar(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bd=1, relief=tk.RAISED)
        self._buttons = {}
        self._images = []
        self.tooltips = {}
        self._normal_bg = self.cget("bg")

    def add_button(self, key, icon, tip, command):
        image = tk.PhotoImage(file=os.path.join(ICON_DIR, icon))
        self._images.append(image)
        button = tk.Button(self, image=image, width=30, height=30, relief=tk.FLAT, bd=1, command=command)
        button.pack(side=tk.LEFT, padx=1, pady=2)
        self._buttons[key] = button
        self.tooltips[key] = Tooltip(button, tip)
        return button

    def add_separator(self):
        tk.Frame(self, width=2, bd=1, relief=tk.SUNKEN).pack(side=tk.LEFT, fill=tk.Y, padx=6, pady=4)

    def set_active(self, key):
        for name, button in self._buttons.items():
            active = name == key
            button.configure(relief=tk.SUNKEN if active else tk.FLAT, bg=ACTIVE_COLOR if active else self._normal_bg)

    def set_enabled(self, key, enabled):
        self._buttons[key].configure(state=tk.NORMAL if enabled else tk.DISABLED)
