"""Панелі режимів роботи: кожен режим (світлота, контраст, корекція R, G, B) має власну панель з повзунками."""
import tkinter as tk
from abc import ABC, abstractmethod

from raster_image import BLUE, GREEN, RED


class ModePanel(tk.LabelFrame, ABC):
    title = ""
    hint = ""

    def __init__(self, parent, pipeline, on_change):
        super().__init__(parent, text=self.title, padx=10, pady=8)
        self.pipeline = pipeline
        self.on_change = on_change
        self._loading = False
        tk.Label(self, text=self.hint, justify=tk.LEFT, wraplength=210, fg="#444").pack(anchor=tk.W, pady=(0, 6))
        self._build()
        tk.Button(self, text="Скинути режим", command=self.reset).pack(anchor=tk.W, pady=(10, 0))

    def _slider(self, label, low, high, color=None):
        var = tk.IntVar(value=0)
        frame = tk.Frame(self)
        frame.pack(fill=tk.X, pady=2)
        tk.Label(frame, text=label, fg=color or "black", width=9, anchor=tk.W).pack(side=tk.LEFT)
        scale = tk.Scale(frame, from_=low, to=high, orient=tk.HORIZONTAL, variable=var, length=170,
                         command=lambda value: self._changed())
        scale.pack(side=tk.LEFT)
        return var

    def _changed(self):
        if self._loading:
            return
        self.store()
        self.on_change()

    def load(self):
        self._loading = True
        try:
            self.fill()
        finally:
            self._loading = False

    def reset(self):
        self._loading = True
        try:
            self.clear()
            self.fill()
        finally:
            self._loading = False
        self.on_change()

    @abstractmethod
    def _build(self):
        pass

    @abstractmethod
    def store(self):
        """Записати значення повзунків у корекцію."""

    @abstractmethod
    def fill(self):
        """Встановити повзунки за значеннями корекції."""

    @abstractmethod
    def clear(self):
        """Скинути корекцію цього режиму."""


class BrightnessPanel(ModePanel):
    title = "Світлота"
    hint = "Зсув усіх компонент R, G, B на однакову величину."

    def _build(self):
        limit = self.pipeline.brightness.LIMIT
        self.value = self._slider("Світлота", -limit, limit)

    def store(self):
        self.pipeline.brightness.delta = self.value.get()

    def fill(self):
        self.value.set(self.pipeline.brightness.delta)

    def clear(self):
        self.pipeline.brightness.reset()


class ContrastPanel(ModePanel):
    title = "Контраст"
    hint = "Розтягування (+) або стискання (−) значень відносно середнього рівня 128."

    def _build(self):
        limit = self.pipeline.contrast.LIMIT
        self.value = self._slider("Контраст, %", -limit, limit)

    def store(self):
        self.pipeline.contrast.percent = self.value.get()

    def fill(self):
        self.value.set(self.pipeline.contrast.percent)

    def clear(self):
        self.pipeline.contrast.reset()


class ColorPanel(ModePanel):
    title = "Корекція R, G, B"
    hint = "Окремий зсув кожної колірної компоненти."

    def _build(self):
        limit = self.pipeline.color.LIMIT
        self.values = {
            RED: self._slider("R (червона)", -limit, limit, "#b00020"),
            GREEN: self._slider("G (зелена)", -limit, limit, "#1b7f2a"),
            BLUE: self._slider("B (синя)", -limit, limit, "#1a4fb0"),
        }

    def store(self):
        for channel, var in self.values.items():
            self.pipeline.color.set(channel, var.get())

    def fill(self):
        for channel, var in self.values.items():
            var.set(self.pipeline.color.offsets[channel])

    def clear(self):
        self.pipeline.color.reset()
