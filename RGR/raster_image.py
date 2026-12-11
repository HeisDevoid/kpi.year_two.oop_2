"""Модель растрового зображення: 24 біти на піксел, порядок байтів R, G, B, рядки зверху вниз."""

CHANNELS = 3
RED, GREEN, BLUE = 0, 1, 2


class RasterImage:
    def __init__(self, width, height, pixels=None):
        if width <= 0 or height <= 0:
            raise ValueError("розміри зображення мають бути додатними")
        size = width * height * CHANNELS
        if pixels is None:
            pixels = bytearray(size)
        elif len(pixels) != size:
            raise ValueError(f"очікувалось {size} байтів, отримано {len(pixels)}")
        self._width = width
        self._height = height
        self._pixels = bytearray(pixels)

    @property
    def width(self):
        return self._width

    @property
    def height(self):
        return self._height

    @property
    def pixels(self):
        return self._pixels

    def copy(self):
        return RasterImage(self._width, self._height, self._pixels)

    def _offset(self, x, y):
        if not (0 <= x < self._width and 0 <= y < self._height):
            raise IndexError(f"піксел ({x}, {y}) поза межами зображення")
        return (y * self._width + x) * CHANNELS

    def get_pixel(self, x, y):
        i = self._offset(x, y)
        return tuple(self._pixels[i:i + CHANNELS])

    def set_pixel(self, x, y, rgb):
        i = self._offset(x, y)
        self._pixels[i:i + CHANNELS] = bytes(rgb)

    def channel(self, index):
        return bytes(self._pixels[index::CHANNELS])

    def set_channel(self, index, data):
        self._pixels[index::CHANNELS] = data

    def to_ppm(self):
        """Дані у форматі PPM (P6), який tkinter.PhotoImage вміє показувати без сторонніх бібліотек."""
        header = f"P6\n{self._width} {self._height}\n255\n".encode("ascii")
        return header + bytes(self._pixels)
