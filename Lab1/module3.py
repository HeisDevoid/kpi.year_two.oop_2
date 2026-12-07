import tkinter as tk

import utils


class _SecondStepDialog:
    def __init__(self, parent):
        self.result = None
        self.window = utils.create_dialog(parent, "Робота2: крок 2", 380, 160)
        self.window.protocol("WM_DELETE_WINDOW", self._on_cancel)
        self.window.bind("<Return>", lambda event: self._on_ok())
        self.window.bind("<Escape>", lambda event: self._on_cancel())

        text = "Крок 2 з 2\n\n\"< Назад\" повертає до першого вікна, \"Так\" завершує роботу"
        tk.Label(self.window, text=text, justify=tk.CENTER, wraplength=340).pack(pady=(18, 0))
        utils.add_buttons(self.window, [
            ("< Назад", self._on_back),
            ("Так", self._on_ok),
            ("Відміна", self._on_cancel),
        ])

    def _on_back(self):
        self.result = utils.BACK
        self.window.destroy()

    def _on_ok(self):
        self.result = utils.OK
        self.window.destroy()

    def _on_cancel(self):
        self.window.destroy()


def run(parent):
    dialog = _SecondStepDialog(parent)
    parent.wait_window(dialog.window)
    return dialog.result
