import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from adjustments import IDENTITY, AdjustmentPipeline, Brightness, ChannelCorrection, Contrast  # noqa: E402
from raster_image import BLUE, GREEN, RED, RasterImage  # noqa: E402


def image_of(*pixels):
    data = bytearray()
    for p in pixels:
        data += bytes(p)
    return RasterImage(len(pixels), 1, data)


class AdjustmentTest(unittest.TestCase):
    def test_identity_luts(self):
        for adjustment in (Brightness(), Contrast(), ChannelCorrection()):
            self.assertTrue(adjustment.is_identity())
            self.assertEqual(adjustment.lut(RED), IDENTITY)

    def test_brightness_clamps(self):
        lut = Brightness(100).lut(GREEN)
        self.assertEqual(lut[0], 100)
        self.assertEqual(lut[200], 255)
        lut = Brightness(-100).lut(GREEN)
        self.assertEqual(lut[50], 0)
        self.assertEqual(lut[150], 50)

    def test_contrast_keeps_middle(self):
        for percent in (-100, -40, 30, 100):
            lut = Contrast(percent).lut(RED)
            self.assertEqual(lut[128], 128)
        self.assertEqual(Contrast(-100).lut(RED)[0], 128)       # мінімальний контраст - сіре
        self.assertEqual(Contrast(100).lut(RED)[100], 16)        # 128 + (100 - 128) * 4
        self.assertEqual(Contrast(100).lut(RED)[200], 255)

    def test_channel_correction_only_its_channel(self):
        correction = ChannelCorrection(red=50, blue=-20)
        self.assertEqual(correction.lut(RED)[10], 60)
        self.assertEqual(correction.lut(GREEN), IDENTITY)
        self.assertEqual(correction.lut(BLUE)[10], 0)


class PipelineTest(unittest.TestCase):
    def test_apply_does_not_change_original(self):
        image = image_of((10, 20, 30), (200, 100, 0))
        pipeline = AdjustmentPipeline()
        pipeline.brightness.delta = 10
        result = pipeline.apply(image)
        self.assertEqual(image.get_pixel(0, 0), (10, 20, 30))
        self.assertEqual(result.get_pixel(0, 0), (20, 30, 40))

    def test_order_brightness_contrast_color(self):
        image = image_of((100, 100, 100))
        pipeline = AdjustmentPipeline()
        pipeline.brightness.delta = 28          # 100 -> 128
        pipeline.contrast.percent = 100         # 128 залишається 128
        pipeline.color.set(RED, 10)             # R: 128 -> 138
        self.assertEqual(pipeline.apply(image).get_pixel(0, 0), (138, 128, 128))

    def test_reset(self):
        pipeline = AdjustmentPipeline()
        pipeline.brightness.delta = 5
        pipeline.contrast.percent = -5
        pipeline.color.set(GREEN, 5)
        self.assertFalse(pipeline.is_identity())
        pipeline.reset()
        self.assertTrue(pipeline.is_identity())

    def test_large_image_is_fast(self):
        import time
        image = RasterImage(1920, 1080, bytes(range(256)) * (1920 * 1080 * 3 // 256))
        pipeline = AdjustmentPipeline()
        pipeline.brightness.delta = 20
        pipeline.contrast.percent = 30
        pipeline.color.set(BLUE, -15)
        start = time.perf_counter()
        pipeline.apply(image)
        self.assertLess(time.perf_counter() - start, 1.0)


if __name__ == "__main__":
    unittest.main()
