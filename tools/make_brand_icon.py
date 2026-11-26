#!/usr/bin/env python3
"""Approved KI AffAIrs logo on a macOS plate; no recoloring, cropping or shadow.

Source: Resources/Assets.xcassets/BrandLogo.imageset/ki-affairs-logo-verlauf.png
(original copied unchanged from kiaffairs_Designkit/assets/Logos, 26.11.2026).
Requires Pillow. Run from any directory: python3 tools/make_brand_icon.py
"""
import json
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "Resources/Assets.xcassets"
SOURCE = ASSETS / "BrandLogo.imageset/ki-affairs-logo-verlauf.png"


def make_icon(logo):
    """1024px master: 824px plate, logo at native size (maximum 483x502)."""
    icon = Image.new("RGBA", (1024, 1024))
    ImageDraw.Draw(icon).rounded_rectangle((100, 100, 923, 923), radius=184, fill="#1A1A1A")
    logo = logo.convert("RGBA")
    # Never enlarge the source. A different, larger source is scaled to the approved size.
    if logo.width > 483 or logo.height > 502:
        logo.thumbnail((483, 502), Image.Resampling.LANCZOS)
    icon.alpha_composite(logo, ((1024 - logo.width) // 2, (1024 - logo.height) // 2))
    return icon


def main():
    logo = Image.open(SOURCE)
    master = make_icon(logo)
    appicon = ASSETS / "AppIcon.appiconset"
    contents = json.loads((appicon / "Contents.json").read_text())
    for entry in contents["images"]:
        size = round(float(entry["size"].split("x")[0]) * float(entry["scale"].rstrip("x")))
        master.resize((size, size), Image.Resampling.LANCZOS).save(appicon / entry["filename"])
    print("OK: App-Icons 16, 32, 64, 128, 256, 512 und 1024 px erzeugt")


if __name__ == "__main__":
    main()
