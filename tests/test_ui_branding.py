"""Verify the actual Windows icon contains small and large images."""
from pathlib import Path
import struct
import unittest
ROOT = Path(__file__).resolve().parents[1]
class BrandingTests(unittest.TestCase):
    def test_icon_directory_has_small_and_hidpi_images(self):
        data = (ROOT / "assets/branding/osdss.ico").read_bytes()
        reserved, kind, count = struct.unpack_from('<HHH', data)
        self.assertEqual((reserved, kind), (0, 1))
        sizes = set()
        for index in range(count):
            width, height, colors, reserved, planes, depth, length, offset = struct.unpack_from('<BBBBHHII', data, 6+16*index)
            sizes.add((width or 256, height or 256))
            self.assertGreater(length, 0)
            self.assertLessEqual(offset+length, len(data))
        self.assertEqual(sizes, {(n,n) for n in (16,20,24,32,40,48,64,128,256)})
if __name__ == '__main__':
    unittest.main()
