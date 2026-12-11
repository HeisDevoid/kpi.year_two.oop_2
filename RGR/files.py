"""Модуль Files: читання та запис файлів зображень (BMP 24 біти на піксел)."""
import os
import struct
from abc import ABC, abstractmethod

from raster_image import CHANNELS, RasterImage


class ImageFileError(Exception):
    pass


class ImageFormat(ABC):
    """Інтерфейс формату файлу. Новий формат додається новим похідним класом."""
    description = ""
    extensions = ()

    def accepts(self, path):
        return os.path.splitext(path)[1].lower() in self.extensions

    @abstractmethod
    def read(self, path):
        pass

    @abstractmethod
    def write(self, path, image):
        pass


class Bmp24Format(ImageFormat):
    description = "BMP 24 біти"
    extensions = (".bmp",)

    FILE_HEADER = struct.Struct("<2sIHHI")
    INFO_HEADER = struct.Struct("<IiiHHIIiiII")
    BI_RGB = 0
    PIXELS_PER_METER = 2835

    @staticmethod
    def row_size(width):
        return (width * CHANNELS + 3) & ~3

    @staticmethod
    def _swap_red_blue(pixels):
        blue = pixels[0::CHANNELS]
        pixels[0::CHANNELS] = pixels[2::CHANNELS]
        pixels[2::CHANNELS] = blue

    def read(self, path):
        with open(path, "rb") as file:
            data = file.read()
        if len(data) < self.FILE_HEADER.size + self.INFO_HEADER.size:
            raise ImageFileError("файл занадто короткий для BMP")
        signature, _, _, _, offset = self.FILE_HEADER.unpack_from(data, 0)
        if signature != b"BM":
            raise ImageFileError("файл не є зображенням BMP")
        (header_size, width, height, planes, bits, compression,
         _, _, _, _, _) = self.INFO_HEADER.unpack_from(data, self.FILE_HEADER.size)
        if header_size < self.INFO_HEADER.size:
            raise ImageFileError("непідтримуваний заголовок BMP (OS/2)")
        if bits != 24 or compression != self.BI_RGB or planes != 1:
            raise ImageFileError(f"підтримуються лише BMP 24 біти без стиснення (у файлі {bits} біт)")
        if width <= 0 or height == 0:
            raise ImageFileError("некоректні розміри зображення")

        bottom_up = height > 0
        height = abs(height)
        stride = self.row_size(width)
        if offset + stride * height > len(data):
            raise ImageFileError("файл пошкоджений: недостатньо даних пікселів")

        line = width * CHANNELS
        pixels = bytearray(line * height)
        for row in range(height):
            start = offset + row * stride
            target = height - 1 - row if bottom_up else row
            pixels[target * line:(target + 1) * line] = data[start:start + line]
        self._swap_red_blue(pixels)
        return RasterImage(width, height, pixels)

    def write(self, path, image):
        width, height = image.width, image.height
        line = width * CHANNELS
        stride = self.row_size(width)
        padding = bytes(stride - line)
        bgr = bytearray(image.pixels)
        self._swap_red_blue(bgr)

        size_image = stride * height
        offset = self.FILE_HEADER.size + self.INFO_HEADER.size
        header = self.FILE_HEADER.pack(b"BM", offset + size_image, 0, 0, offset)
        info = self.INFO_HEADER.pack(self.INFO_HEADER.size, width, height, 1, 24, self.BI_RGB, size_image,
                                     self.PIXELS_PER_METER, self.PIXELS_PER_METER, 0, 0)
        with open(path, "wb") as file:
            file.write(header)
            file.write(info)
            for row in range(height - 1, -1, -1):
                file.write(bgr[row * line:(row + 1) * line])
                file.write(padding)


class ImageFiles:
    """Фасад модуля: вибирає формат за розширенням файлу."""
    formats = [Bmp24Format()]

    @classmethod
    def find_format(cls, path):
        for image_format in cls.formats:
            if image_format.accepts(path):
                return image_format
        raise ImageFileError(f"невідомий формат файлу: {os.path.basename(path)}")

    @classmethod
    def read(cls, path):
        return cls.find_format(path).read(path)

    @classmethod
    def write(cls, path, image):
        cls.find_format(path).write(path, image)

    @classmethod
    def file_types(cls):
        types = [(f.description, " ".join("*" + e for e in f.extensions)) for f in cls.formats]
        return types + [("Усі файли", "*.*")]
