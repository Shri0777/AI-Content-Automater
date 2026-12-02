"""The figure cover: a cover led by the one number that matters.

Like a chart on a data post's cover: the topic, the headline as the title,
the number big, what it means, and a before-and-after pair of bars when
the article gives both numbers. studio/slides.py uses it as the first slide
of any news post that has a figure.
"""

from studio.posters import font_of, line_height
from studio.slide_parts import (
    TextStyle,
    draw_centred,
    kicker_row,
    make_row,
    room_left,
    scaled,
    text_width,
)

FIGURE_SIZES = [300, 260, 220, 190, 160, 130, 110, 90, 72]
# The headline above the figure is the slide's title.
FIGURE_TITLE_SIZES = [76, 68, 60, 54, 48, 44]
LABEL_SIZES = [52, 48, 44, 40, 36]
BAR_HEIGHT = 44


def bars_height(frame, bars):
    """Return the height the comparison bars need (0 without bars)."""
    each = line_height(font_of(scaled(frame, 36))) + scaled(frame, BAR_HEIGHT + 28)
    return each * len(bars)


def draw_bars(frame, bars, top):
    """Draw two labelled bars, their lengths in proportion to their amounts."""
    font = font_of(scaled(frame, 36))
    largest = 0
    for bar in bars:
        largest = max(largest, bar["amount"])
    # The first bar ("before") is quiet, the second ("after") stands out.
    colours = [frame.palette.muted, frame.palette.accent]
    text = frame.palette.text
    y = top
    for index, bar in enumerate(bars):
        frame.draw.text((frame.margin, y), bar["label"], font=font, fill=text)
        display_width = frame.draw.textlength(bar["display"], font=font)
        display_x = frame.margin + text_width(frame) - display_width
        frame.draw.text((display_x, y), bar["display"], font=font, fill=text)
        y = y + line_height(font)
        share = bar["amount"] / largest if largest else 0
        length = max(scaled(frame, 12), int(text_width(frame) * share))
        box = [frame.margin, y, frame.margin + length, y + scaled(frame, BAR_HEIGHT)]
        frame.draw.rectangle(box, fill=colours[index % 2])
        y = y + scaled(frame, BAR_HEIGHT + 28)


def draw_figure_cover(frame, deck, number):
    """Draw a cover led by the figure: the topic, the headline as the title,
    the number big, what it means, and bars if any (like a chart cover)."""
    figure = deck.figure
    palette = frame.palette
    bars = figure.get("compare") or []
    rows = []
    if deck.kicker:
        rows.append(kicker_row(frame, deck.kicker))
    title_style = TextStyle(FIGURE_TITLE_SIZES, palette.text, bold=True)
    title_room = (3, room_left(frame, rows) // 3)
    title = make_row(frame, deck.headline, title_style, title_room)
    title.gap = scaled(frame, 40)
    rows.append(title)
    # Keep room for at least two lines of the label below the number.
    label_room = 2 * scaled(frame, LABEL_SIZES[-1]) * 6 // 5
    room = (1, room_left(frame, rows) - bars_height(frame, bars) - label_room)
    value_style = TextStyle(FIGURE_SIZES, palette.accent, bold=True)
    rows.append(make_row(frame, figure["value"], value_style, room))
    room = (3, room_left(frame, rows) - bars_height(frame, bars))
    label = make_row(frame, figure["label"], TextStyle(LABEL_SIZES, palette.text), room)
    label.gap = scaled(frame, 40)
    rows.append(label)
    bottom = draw_centred(frame, rows, bars_height(frame, bars))
    if bars:
        draw_bars(frame, bars, bottom)
