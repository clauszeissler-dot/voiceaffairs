"""Geometry and source integrity of the approved macOS icon (no app required)."""
import importlib.util
from pathlib import Path
import unittest
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "Resources/Assets.xcassets/BrandLogo.imageset/ki-affairs-logo-verlauf.png"

class BrandIconTests(unittest.TestCase):
    def test_native_logo_is_centered_without_upscaling_or_pixel_changes(self):
        spec = importlib.util.spec_from_file_location("brand_icon", ROOT / "tools/make_brand_icon.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        logo = Image.open(SOURCE).convert("RGBA")
        icon = module.make_icon(logo)
        self.assertEqual(icon.size, (1024, 1024))
        self.assertEqual(icon.getpixel((0, 0))[3], 0)
        self.assertEqual(icon.getpixel((110, 512)), (26, 26, 26, 255))
        # Compare the entire logo region against an unscaled composite on the plate.
        expected = Image.new("RGBA", logo.size, (26, 26, 26, 255))
        expected.alpha_composite(logo)
        x, y = (1024 - logo.width) // 2, (1024 - logo.height) // 2
        self.assertEqual(icon.crop((x, y, x + logo.width, y + logo.height)).tobytes(), expected.tobytes())

if __name__ == "__main__":
    unittest.main()
