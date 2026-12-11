import os
import struct
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from files import Bmp24Format, ImageFileError, ImageFiles  # noqa: E402
from raster_image import RasterImage  # noqa: E402


def gradient(width, height):
    image = RasterImage(width, height)
    for y in range(height):
        for x in range(width):
            image.set_pixel(x, y, ((x * 37) % 256, (y * 53) % 256, (x + y) % 256))
    return image


class BmpTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.dir.name, "test.bmp")

    def tearDown(self):
        self.dir.cleanup()

    def test_round_trip_with_row_padding(self):
        for width in (1, 2, 3, 5, 7, 64):
            image = gradient(width, 4)
            ImageFiles.write(self.path, image)
            loaded = ImageFiles.read(self.path)
            self.assertEqual((loaded.width, loaded.height), (width, 4))
            self.assertEqual(loaded.pixels, image.pixels)

    def test_file_layout(self):
        image = RasterImage(3, 2)
        image.set_pixel(0, 0, (255, 0, 0))     # лівий верхній - червоний
        image.set_pixel(0, 1, (0, 0, 255))     # лівий нижній - синій
        ImageFiles.write(self.path, image)
        with open(self.path, "rb") as f:
            data = f.read()
        stride = Bmp24Format.row_size(3)
        self.assertEqual(stride, 12)
        self.assertEqual(len(data), 54 + stride * 2)
        self.assertEqual(data[:2], b"BM")
        # рядки записані знизу вгору, байти у порядку B, G, R
        self.assertEqual(data[54:57], bytes((255, 0, 0)))            # нижній рядок: синій
        self.assertEqual(data[54 + stride:57 + stride], bytes((0, 0, 255)))  # верхній рядок: червоний

    def test_top_down_bmp(self):
        image = gradient(4, 3)
        Bmp24Format().write(self.path, image)
        with open(self.path, "rb") as f:
            data = bytearray(f.read())
        stride = Bmp24Format.row_size(4)
        rows = [data[54 + i * stride:54 + (i + 1) * stride] for i in range(3)]
        data[54:] = b"".join(reversed(rows))
        struct.pack_into("<i", data, 22, -3)
        with open(self.path, "wb") as f:
            f.write(data)
        self.assertEqual(ImageFiles.read(self.path).pixels, image.pixels)

    def test_rejects_other_bit_depth(self):
        ImageFiles.write(self.path, gradient(2, 2))
        with open(self.path, "r+b") as f:
            f.seek(28)
            f.write(struct.pack("<H", 32))
        with self.assertRaises(ImageFileError):
            ImageFiles.read(self.path)

    def test_rejects_not_bmp(self):
        with open(self.path, "wb") as f:
            f.write(b"\x89PNG" + bytes(100))
        with self.assertRaises(ImageFileError):
            ImageFiles.read(self.path)

    def test_unknown_extension(self):
        with self.assertRaises(ImageFileError):
            ImageFiles.write(os.path.join(self.dir.name, "x.jpg"), gradient(1, 1))


if __name__ == "__main__":
    unittest.main()
