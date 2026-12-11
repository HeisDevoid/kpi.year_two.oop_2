"""Документ: відкрите зображення, його корекції та стан файлу (модель для головного вікна)."""
import os

from adjustments import AdjustmentPipeline
from files import ImageFiles


class ImageDocument:
    def __init__(self):
        self.path = None
        self.original = None
        self.pipeline = AdjustmentPipeline()
        self.modified = False
        self._result = None
        self._listeners = []

    def add_listener(self, listener):
        self._listeners.append(listener)

    def _notify(self):
        for listener in self._listeners:
            listener(self)

    @property
    def has_image(self):
        return self.original is not None

    @property
    def name(self):
        return os.path.basename(self.path) if self.path else "без назви"

    def open(self, path):
        image = ImageFiles.read(path)
        self.path = path
        self.original = image
        self.pipeline.reset()
        self.modified = False
        self._result = None
        self._notify()

    def result(self):
        if self.original is None:
            return None
        if self._result is None:
            self._result = self.pipeline.apply(self.original)
        return self._result

    def adjustments_changed(self):
        self._result = None
        self.modified = not self.pipeline.is_identity()
        self._notify()

    def reset(self):
        self.pipeline.reset()
        self.adjustments_changed()

    def save(self, path=None):
        if self.original is None:
            return
        target = path or self.path
        ImageFiles.write(target, self.result())
        self.path = target
        self.original = self.result()
        self.pipeline.reset()
        self._result = None
        self.modified = False
        self._notify()
