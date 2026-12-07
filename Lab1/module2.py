import tkinter as tk

import utils


class _FirstStepDialog:
    def __init__(self, parent):
        self.result = None
        self.window = utils.create_dialog(parent, "Робота2: крок 1", 360, 160)
        self.window.protocol("WM_DELETE_WINDOW", self._on_cancel)
        self.window.bind("<Return>", lambda event: self._on_next())
        self.window.bind("<Escape>", lambda event: self._on_cancel())

        text = "Крок 1 з 2\n\nНатисніть \"Далі >\", щоб перейти до наступного вікна"
        tk.Label(self.window, text=text, justify=tk.CENTER).pack(pady=(18, 0))
        utils.add_buttons(self.window, [("Далі >", self._on_next), ("Відміна", self._on_cancel)])

    def _on_next(self):
        self.result = utils.NEXT
        self.window.destroy()

    def _on_cancel(self):
        self.window.destroy()


def run(parent):
    dialog = _FirstStepDialog(parent)
    parent.wait_window(dialog.window)
    return dialog.result
