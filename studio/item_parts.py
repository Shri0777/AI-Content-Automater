"""The small parts of a guide's item and step slides: proof chips and a
checklist (studio/guide_slides.py).

A chip is a rounded box with a muted label and a bold value, such as
"Stars 82.8k" or "Price $0": the article's own proof that an item is worth
trying. Chips sit side by side and wrap onto a new line when one would run
past the margin. A checklist line is a tick in the accent colour with the
words beside it.
"""

from studio.posters import fit_lines, font_of, line_height, wrap_text
from studio.slide_parts import scaled, text_width

# Design sizes (for a 1080-pixel slide) of a chip's label and value.
CHIP_LABEL_SIZE = 30
CHIP_VALUE_SIZE = 36
# Space beside a chip's words, and above and below them.
CHIP_PADDING = 22
CHIP_HEIGHT_PADDING = 18
CHIP_GAP = 18
# Inter's capital letters are about this share of the font size tall.
CAP_HEIGHT = 0.73
CHECK_SIZE = 40
CHECK_GAP = 16
TICK = "✓"


def chip_fonts(frame, percent):
    """Return the label and value fonts of a chip, shrunk to percent."""
    label = font_of(scaled(frame, CHIP_LABEL_SIZE * percent // 100))
    value = font_of(scaled(frame, CHIP_VALUE_SIZE * percent // 100), True)
    return label, value


def chip_boxes(frame, chips, percent):
    """Return each chip's (x, y, width, height), from the slide's left margin
    and the top of the chips, wrapping onto a new line when needed."""
    label_font, value_font = chip_fonts(frame, percent)
    padding = scaled(frame, CHIP_PADDING)
    gap = scaled(frame, CHIP_GAP)
    height = value_font.size + 2 * scaled(frame, CHIP_HEIGHT_PADDING)
    boxes = []
    x = 0
    y = 0
    for chip in chips:
        width = int(
            frame.draw.textlength(f"{chip['label']} ", font=label_font)
            + frame.draw.textlength(chip["value"], font=value_font)
            + 2 * padding
        )
        width = min(width, text_width(frame))
        if x > 0 and x + width > text_width(frame):
            x = 0
            y = y + height + gap
        boxes.append((x, y, width, height))
        x = x + width + gap
    return boxes


def chips_height(frame, chips, percent):
    """Return the height the chips need (0 for none)."""
    boxes = chip_boxes(frame, chips, percent)
    if not boxes:
        return 0
    x, y, width, height = boxes[-1]
    return y + height


def draw_chips(frame, chips, top, percent):
    """Draw the chips from top: an accent outline, a muted label and a value."""
    boxes = chip_boxes(frame, chips, percent)
    outline = max(2, frame.image.width * 3 // 1080)
    for chip, (x, y, width, height) in zip(chips, boxes, strict=True):
        left = frame.margin + x
        box = (left, top + y, left + width, top + y + height)
        frame.draw.rounded_rectangle(
            box, radius=height // 2, outline=frame.palette.accent, width=outline
        )
        draw_chip_words(frame, chip, (left, top + y + height // 2), percent)


def draw_chip_words(frame, chip, place, percent):
    """Draw a chip's label and value on one baseline, centred at place's
    height, starting from place's x."""
    label_font, value_font = chip_fonts(frame, percent)
    left, middle = place
    x = left + scaled(frame, CHIP_PADDING)
    baseline = middle + int(value_font.size * CAP_HEIGHT) // 2
    label = f"{chip['label']} "
    muted = frame.palette.muted
    frame.draw.text((x, baseline), label, font=label_font, fill=muted, anchor="ls")
    x = x + frame.draw.textlength(label, font=label_font)
    value = chip["value"]
    text = frame.palette.text
    frame.draw.text((x, baseline), value, font=value_font, fill=text, anchor="ls")


def check_lines(frame, checks, percent):
    """Return (font, [lines of each check]), each check at most 2 lines."""
    font = font_of(scaled(frame, CHECK_SIZE * percent // 100))
    indent = int(frame.draw.textlength(f"{TICK}  ", font=font))
    width = text_width(frame) - indent
    wrapped = []
    for check in checks:
        lines = wrap_text(frame.draw, check, font, width)
        wrapped.append(fit_lines(frame.draw, lines, font, width, 2))
    return font, wrapped


def checks_height(frame, checks, percent):
    """Return the height the checklist needs (0 for none)."""
    font, wrapped = check_lines(frame, checks, percent)
    total = 0
    for lines in wrapped:
        total = total + len(lines) * line_height(font) + scaled(frame, CHECK_GAP)
    return total


def draw_checks(frame, checks, top, percent):
    """Draw each check from top: an accent tick, then its words."""
    font, wrapped = check_lines(frame, checks, percent)
    indent = int(frame.draw.textlength(f"{TICK}  ", font=font))
    y = top
    for lines in wrapped:
        frame.draw.text((frame.margin, y), TICK, font=font, fill=frame.palette.accent)
        for line in lines:
            frame.draw.text(
                (frame.margin + indent, y), line, font=font, fill=frame.palette.text
            )
            y = y + line_height(font)
        y = y + scaled(frame, CHECK_GAP)
