"""Helpers for the slide tests: compare a slide with its reference image.

After a deliberate change to the slide design, look at the new slides, then
save them as the new references with:

    UPDATE_GOLDEN_IMAGES=1 uv run pytest studio/tests/test_slides.py \
        studio/tests/test_guide_slides.py
"""

import os
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageChops

GOLDEN_FOLDER = Path(__file__).parent / "golden"
PORTRAIT = (1080, 1350)
SQUARE = (1080, 1080)
# A pixel counts as different if any colour channel moved more than this.
PIXEL_TOLERANCE = 24
# At most this share of pixels may differ (font smoothing can vary a little).
MAX_DIFFERENT_SHARE = 0.002


def as_image(png):
    """Return PNG bytes as a Pillow RGB image."""
    return Image.open(BytesIO(png)).convert("RGB")


def mark_if_changed(value):
    """Return 255 for a pixel that changed beyond the tolerance, else 0."""
    return 255 if value > PIXEL_TOLERANCE else 0


def share_of_different_pixels(first, second):
    """Return the share (0 to 1) of pixels that differ beyond the tolerance."""
    difference = ImageChops.difference(first, second).convert("L")
    changed = difference.point(mark_if_changed)
    return changed.histogram()[255] / (first.width * first.height)


def matches_golden(image, name):
    """Return True if image matches the reference image called name."""
    golden_path = GOLDEN_FOLDER / f"{name}.png"
    if os.environ.get("UPDATE_GOLDEN_IMAGES") == "1":
        GOLDEN_FOLDER.mkdir(exist_ok=True)
        image.save(golden_path)
    golden = Image.open(golden_path).convert("RGB")
    assert image.size == golden.size
    return share_of_different_pixels(image, golden) <= MAX_DIFFERENT_SHARE
