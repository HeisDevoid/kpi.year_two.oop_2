import tkinter as tk

NEXT = "next"
BACK = "back"
OK = "ok"


def create_dialog(parent, title, width, height):
    window = tk.Toplevel(parent)
    window.title(title)
    window.resizable(False, False)
    window.transient(parent)
    parent.update_idletasks()
    x = parent.winfo_rootx() + (parent.winfo_width() - width) // 2
    y = parent.winfo_rooty() + (parent.winfo_height() - height) // 2
    window.geometry(f"{width}x{height}+{x}+{y}")
    window.grab_set()
    window.focus_set()
    return window


def add_buttons(window, buttons):
    frame = tk.Frame(window)
    frame.pack(side=tk.BOTTOM, pady=12)
    for text, command in buttons:
        tk.Button(frame, text=text, width=10, command=command).pack(side=tk.LEFT, padx=5)
    return frame
