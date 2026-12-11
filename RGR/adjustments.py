"""Корекції зображення: світлота, контраст та корекція компонент R, G, B.

Кожна корекція є поточковою операцією: нове значення компоненти залежить лише від старого.
Тому для кожного каналу досить обчислити таблицю перетворення (LUT) на 256 значень
і застосувати її до всіх пікселів одним викликом bytes.translate().
"""
from abc import ABC, abstractmethod

from raster_image import BLUE, GREEN, RED

IDENTITY = bytes(range(256))


def clamp(value):
    if value < 0:
        return 0
    if value > 255:
        return 255
    return int(round(value))


class Adjustment(ABC):
    name = ""

    @abstractmethod
    def transfer(self, value, channel):
        """Нове значення компоненти channel для старого значення value (0..255)."""

    @abstractmethod
    def reset(self):
        pass

    @abstractmethod
    def is_identity(self):
        pass

    def lut(self, channel):
        if self.is_identity():
            return IDENTITY
        return bytes(clamp(self.transfer(v, channel)) for v in range(256))


class Brightness(Adjustment):
    name = "Світлота"
    LIMIT = 255

    def __init__(self, delta=0):
        self.delta = delta

    def transfer(self, value, channel):
        return value + self.delta

    def reset(self):
        self.delta = 0

    def is_identity(self):
        return self.delta == 0


class Contrast(Adjustment):
    """percent від -100 (сіре зображення) до +100 (контраст у 4 рази)."""
    name = "Контраст"
    LIMIT = 100
    MIDDLE = 128

    def __init__(self, percent=0):
        self.percent = percent

    @property
    def factor(self):
        return ((100 + self.percent) / 100) ** 2

    def transfer(self, value, channel):
        return self.MIDDLE + (value - self.MIDDLE) * self.factor

    def reset(self):
        self.percent = 0

    def is_identity(self):
        return self.percent == 0


class ChannelCorrection(Adjustment):
    name = "Корекція R, G, B"
    LIMIT = 255

    def __init__(self, red=0, green=0, blue=0):
        self.offsets = [red, green, blue]

    def set(self, channel, value):
        self.offsets[channel] = value

    def transfer(self, value, channel):
        return value + self.offsets[channel]

    def reset(self):
        self.offsets = [0, 0, 0]

    def is_identity(self):
        return not any(self.offsets)


class AdjustmentPipeline:
    """Послідовність корекцій. Застосовується до оригіналу, тому зміни не накопичують похибку."""

    def __init__(self):
        self.brightness = Brightness()
        self.contrast = Contrast()
        self.color = ChannelCorrection()

    @property
    def adjustments(self):
        return [self.brightness, self.contrast, self.color]

    def is_identity(self):
        return all(a.is_identity() for a in self.adjustments)

    def reset(self):
        for a in self.adjustments:
            a.reset()

    def channel_lut(self, channel):
        lut = IDENTITY
        for adjustment in self.adjustments:
            lut = lut.translate(adjustment.lut(channel))
        return lut

    def apply(self, image):
        result = image.copy()
        if self.is_identity():
            return result
        for channel in (RED, GREEN, BLUE):
            result.set_channel(channel, image.channel(channel).translate(self.channel_lut(channel)))
        return result

    def describe(self):
        r, g, b = self.color.offsets
        return (f"світлота {self.brightness.delta:+d}, контраст {self.contrast.percent:+d}%, "
                f"R {r:+d}, G {g:+d}, B {b:+d}")
