import os
import tkinter as tk

ICON_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "icons")
TIP_DELAY = 500
PRESSED_COLOR = "#cfe3f7"


class Toolbar:
    def __init__(self, parent):
        self.frame = tk.Frame(parent, bd=1, relief=tk.RAISED)
        self.frame.pack(side=tk.TOP, fill=tk.X)
        self.buttons = {}
        self.tips = {}
        self.images = []
        self.tip_window = None
        self.tip_job = None
        self.normal_color = self.frame.cget("bg")

    def add_button(self, key, icon, tip, command):
        image = tk.PhotoImage(file=os.path.join(ICON_DIR, icon))
        self.images.append(image)
        button = tk.Button(self.frame, image=image, width=28, height=28, relief=tk.FLAT, bd=1, command=command)
        button.pack(side=tk.LEFT, padx=1, pady=2)
        button.bind("<Enter>", lambda event: self.on_notify(key))
        button.bind("<Leave>", lambda event: self.hide_tip())
        button.bind("<ButtonPress-1>", lambda event: self.hide_tip(), add="+")
        self.buttons[key] = button
        self.tips[key] = tip

    def press(self, key):
        for name, button in self.buttons.items():
            if name == key:
                button.config(relief=tk.SUNKEN, bg=PRESSED_COLOR)
            else:
                button.config(relief=tk.FLAT, bg=self.normal_color)

    def on_notify(self, key):
        self.hide_tip()
        self.tip_job = self.frame.after(TIP_DELAY, lambda: self.show_tip(key))

    def show_tip(self, key):
        self.tip_job = None
        button = self.buttons[key]
        x = button.winfo_rootx() + 6
        y = button.winfo_rooty() + button.winfo_height() + 4
        self.tip_window = tk.Toplevel(self.frame)
        self.tip_window.wm_overrideredirect(True)
        self.tip_window.geometry(f"+{x}+{y}")
        tk.Label(self.tip_window, text=self.tips[key], bg="#ffffe1", relief=tk.SOLID, bd=1, padx=4).pack()

    def hide_tip(self):
        if self.tip_job:
            self.frame.after_cancel(self.tip_job)
            self.tip_job = None
        if self.tip_window:
            self.tip_window.destroy()
            self.tip_window = None
