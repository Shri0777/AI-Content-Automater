"""The parts every slide is drawn with: a frame, rows of text and a footer.

studio/slides.py uses these to lay out each kind of slide. Sizes are
designed for a 1080-pixel slide and scaled to the real size, so any width
and height work: the portrait slides and the square share image alike.
"""

from dataclasses import dataclass, field

from PIL import Image, ImageDraw

from studio.palette import Palette
from studio.posters import fit_lines, fit_text, font_of, line_height, wrap_text

# Slides are designed for a 1080-pixel side; other sizes scale from it.
DESIGN_SIDE = 1080
SMALL_SIZES = [34]
# The topic's name above a cover's headline.
KICKER_SIZES = [38]


@dataclass
class Deck:
    """Everything written on a post's slides, and how they look."""

    headline: str
    palette: Palette
    source_name: str = ""
    # A small line above the headline on the cover: the topic's name.
    kicker: str = ""
    # A muted second headline line on the cover; "" for none.
    subhead: str = ""
    # The account's handle, such as "@yourbrand", at the top of every slide.
    handle: str = ""
    points: list = field(default_factory=list)
    figure: dict = field(default_factory=dict)
    quote: dict = field(default_factory=dict)
    takeaway: str = ""
    # A guide's reference sheet: [{"term", "detail"}]; empty for news.
    sheet: list = field(default_factory=list)
    # "news" or "guide": which slides are drawn (studio/slides.py).
    post_format: str = "news"
    # A guide's layout: "list", "sheet", "steps" or "compare"
    # (studio/guide_slides.py); "" for news and older guides (a sheet).
    guide_kind: str = ""
    # A list guide's items or a steps guide's steps, one slide each.
    items: list = field(default_factory=list)
    # A compare guide's table: {"columns": [...], "rows": [[...]]}.
    table: dict = field(default_factory=dict)
    # The AI artwork for the cover, as image bytes; empty for plain type.
    artwork: bytes = b""


@dataclass
class Frame:
    """One slide being drawn: its image, its colours and its text area."""

    image: Image.Image
    draw: ImageDraw.ImageDraw
    palette: Palette
    margin: int
    # Where the text area starts (lower on a cover with artwork).
    top: int


@dataclass
class TextStyle:
    """How a piece of text looks: design sizes (biggest first), colour, weight."""

    sizes: list
    colour: tuple
    bold: bool = False


@dataclass
class Row:
    """Some lines of text drawn in one font and colour."""

    lines: list
    font: object
    colour: tuple
    # Space left empty below the row.
    gap: int = 0


def new_frame(palette, width, height):
    """Return an empty slide of width x height in the background colour."""
    image = Image.new("RGB", (width, height), palette.background)
    margin = min(width, height) // 12
    return Frame(image, ImageDraw.Draw(image), palette, margin, margin)


def scaled(frame, size):
    """Return a size designed for a 1080-pixel slide, scaled to this one."""
    side = min(frame.image.width, frame.image.height)
    return max(12, size * side // DESIGN_SIDE)


def scaled_sizes(frame, sizes):
    """Return a list of design sizes scaled to this slide."""
    result = []
    for size in sizes:
        result.append(scaled(frame, size))
    return result


def text_width(frame):
    """Return how wide a line of text may be."""
    return frame.image.width - 2 * frame.margin


def footer_font(frame):
    """Return the small font of the footer (source and slide number)."""
    return font_of(scaled(frame, 30))


def text_bottom(frame):
    """Return the lowest y the slide's text may reach, above the footer."""
    footer = line_height(footer_font(frame))
    return frame.image.height - frame.margin - footer - frame.margin // 2


def rows_height(rows):
    """Return the height the rows need, gaps included."""
    total = 0
    for row in rows:
        total = total + len(row.lines) * line_height(row.font) + row.gap
    return total


def room_left(frame, rows):
    """Return the height still free in the text area below rows."""
    return text_bottom(frame) - frame.top - rows_height(rows)


def draw_rows(frame, rows, top):
    """Draw rows from top, at the left margin; return the y below them."""
    y = top
    for row in rows:
        for line in row.lines:
            frame.draw.text((frame.margin, y), line, font=row.font, fill=row.colour)
            y = y + line_height(row.font)
        y = y + row.gap
    return y


def draw_centred(frame, rows, extra_height=0):
    """Draw rows in the middle of the text area; return the y below them.

    extra_height keeps room below the rows for something else (the bars).
    """
    room = text_bottom(frame) - frame.top
    block = rows_height(rows) + extra_height
    top = frame.top + max(0, (room - block) // 2)
    return draw_rows(frame, rows, top)


def draw_header(frame, left, right):
    """Draw the handle on the left and the slide's place ("02 / 05") on the
    right at the top, and move the text area below them.

    Nothing is drawn, and the text area stays, when both are empty.
    """
    if not left and not right:
        return
    font = footer_font(frame)
    bold = font_of(font.size, True)
    y = frame.margin
    if left:
        frame.draw.text((frame.margin, y), left, font=bold, fill=frame.palette.text)
    if right:
        x = frame.image.width - frame.margin - frame.draw.textlength(right, font=font)
        frame.draw.text((x, y), right, font=font, fill=frame.palette.muted)
    frame.top = frame.margin + line_height(font) + scaled(frame, 40)


def draw_footer(frame, left, right):
    """Draw the source on the left and the slide number on the right."""
    font = footer_font(frame)
    y = frame.image.height - frame.margin - line_height(font)
    right_width = frame.draw.textlength(right, font=font)
    room = text_width(frame) - int(right_width) - frame.margin // 2
    muted = frame.palette.muted
    if left and room > 0:
        lines = wrap_text(frame.draw, left, font, room)
        lines = fit_lines(frame.draw, lines, font, room, 1)
        frame.draw.text((frame.margin, y), lines[0], font=font, fill=muted)
    x = frame.image.width - frame.margin - right_width
    frame.draw.text((x, y), right, font=font, fill=muted)


def make_row(frame, text, style, room):
    """Return a Row of text in the biggest size of style that fits room.

    room is (max_lines, max_height).
    """
    max_lines, max_height = room
    fonts = []
    for size in scaled_sizes(frame, style.sizes):
        fonts.append(font_of(size, style.bold))
    room = (max_lines, max(1, max_height))
    font, lines = fit_text(frame.draw, text, text_width(frame), fonts, room)
    return Row(lines, font, style.colour)


def small_row(frame, text, colour, gap=24):
    """Return a Row of small text (at most 2 lines), such as a kicker."""
    style = TextStyle(SMALL_SIZES, colour)
    row = make_row(frame, text, style, (2, room_left(frame, [])))
    row.gap = scaled(frame, gap)
    return row


def kicker_row(frame, kicker):
    """Return the topic's name as a bold label above the headline."""
    style = TextStyle(KICKER_SIZES, frame.palette.accent, bold=True)
    row = make_row(frame, kicker.upper(), style, (1, room_left(frame, [])))
    row.gap = scaled(frame, 28)
    return row
