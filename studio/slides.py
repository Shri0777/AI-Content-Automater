"""Lay out a post's slides (post_creation.md, "What a post is now").

render_slides() draws one portrait image per slide. News has at most
MAX_NEWS_SLIDES slides (the Instagram audit of 2026-12-01 found 6 and 7
slide carousels did no better than the account's usual post):

    cover (the figure's number on it, when there is one) -> key points
    -> quote (if any) -> closing (the takeaway and the source)

With AI artwork the artwork stays on the cover and the figure follows it.

A guide (something that stays useful) is laid out by its kind, in up to 10
slides (studio/guide_slides.py): one item or step a slide, a numbered
reference sheet, or a comparison table, then tips and the closing slide.

Each news slide holds one idea in big type, so it can be read in two
seconds. render_share_image() draws the one image for platforms that show a
single picture: a guide's table or sheet (a list's items as a sheet), else
the cover (with its figure, if any).
slides_to_pdf() joins the slides into the PDF of a LinkedIn document post.
The parts every slide is drawn with are in studio/slide_parts.py.
"""

from io import BytesIO

from PIL import Image

from studio.figure_slides import draw_figure_cover
from studio.guide_slides import draw_list_item, draw_step, guide_plan, share_slide
from studio.posters import font_of, line_height, open_artwork, to_png_bytes
from studio.sheet_slides import draw_sheet
from studio.slide_parts import (
    TextStyle,
    draw_centred,
    draw_footer,
    draw_header,
    draw_rows,
    kicker_row,
    make_row,
    new_frame,
    room_left,
    scaled,
    small_row,
)
from studio.table_slides import draw_table

# Design sizes (for a 1080-pixel slide), biggest first.
HEADLINE_SIZES = [112, 100, 88, 78, 68, 60, 52]
BODY_SIZES = [64, 58, 52, 48, 44, 40]
# The quote is the biggest text on its slide.
QUOTE_SIZES = [80, 72, 66, 60, 54, 48, 44, 40]
MAX_NEWS_SLIDES = 5
# Point slides start this far below the top, so swiping keeps text in place.
POINT_TOP = 150


def draw_cover(frame, deck, number):
    """Draw the cover: the topic and the headline, with artwork if any."""
    if deck.artwork:
        band = frame.image.height * 2 // 5
        artwork = open_artwork(deck.artwork, frame.image.width, band)
        frame.image.paste(artwork.convert("RGB"), (0, 0))
        frame.top = band + frame.margin // 2
    rows = []
    if deck.kicker:
        rows.append(kicker_row(frame, deck.kicker))
    style = TextStyle(HEADLINE_SIZES, frame.palette.text, bold=True)
    # Keep two lines of room for the subhead below the headline.
    reserved = 0
    if deck.subhead:
        reserved = 2 * line_height(font_of(scaled(frame, HEADLINE_SIZES[-1])))
    room = (6, room_left(frame, rows) - reserved)
    headline = make_row(frame, deck.headline, style, room)
    rows.append(headline)
    if deck.subhead:
        rows.append(subhead_row(frame, deck.subhead, headline, rows))
    draw_centred(frame, rows)


def subhead_row(frame, subhead, headline, rows):
    """Return the subhead in the muted colour, never bigger than the headline."""
    sizes = []
    for size in HEADLINE_SIZES:
        if scaled(frame, size) <= headline.font.size:
            sizes.append(size)
    style = TextStyle(sizes or HEADLINE_SIZES[-1:], frame.palette.muted, bold=True)
    return make_row(frame, subhead, style, (3, room_left(frame, rows)))


def draw_point(frame, deck, number):
    """Draw one key point, with its number and the headline above it."""
    palette = frame.palette
    frame.top = frame.top + scaled(frame, POINT_TOP)
    rows = [small_row(frame, deck.headline, palette.muted, gap=16)]
    if deck.post_format == "guide":
        # A guide's items are numbered already; its tips are labelled.
        rows.append(kicker_row(frame, f"Tip {number}"))
    else:
        numeral = TextStyle([150], palette.accent, bold=True)
        room = (1, room_left(frame, rows))
        rows.append(make_row(frame, f"{number}", numeral, room))
    style = TextStyle(BODY_SIZES, palette.text)
    point = deck.points[number - 1]
    rows.append(make_row(frame, point, style, (9, room_left(frame, rows))))
    draw_rows(frame, rows, frame.top)


def draw_quote(frame, deck, number):
    """Draw the quote, word for word and as the biggest text, with who said it."""
    palette = frame.palette
    mark_style = TextStyle([200], palette.accent, bold=True)
    mark = make_row(frame, "\u201c", mark_style, (1, room_left(frame, [])))
    speaker = deck.quote.get("speaker") or deck.source_name
    by = small_row(frame, f"\u2014 {speaker}", palette.muted)
    room = (8, room_left(frame, [mark, by]) - scaled(frame, 40))
    style = TextStyle(QUOTE_SIZES, palette.text, bold=True)
    words = make_row(frame, deck.quote["text"], style, room)
    words.gap = scaled(frame, 40)
    draw_centred(frame, [mark, words, by])


def draw_closing(frame, deck, number):
    """Draw the closing slide: why it matters, then where the story is from."""
    palette = frame.palette
    label = "WHY IT MATTERS"
    if deck.post_format == "guide":
        label = "WHEN TO USE IT"
    message = deck.takeaway
    if not message:
        label = "IN SHORT"
        message = deck.headline
    rows = [small_row(frame, label, palette.accent)]
    after = [small_row(frame, f"Full story: {deck.source_name}", palette.muted)]
    if deck.post_format == "guide":
        # A guide is a reference: saving it is the useful thing to do.
        after.insert(0, small_row(frame, "SAVE THIS FOR LATER", palette.accent))
    room = (6, room_left(frame, rows + after) - scaled(frame, 48))
    style = TextStyle(BODY_SIZES, palette.text, bold=True)
    takeaway = make_row(frame, message, style, room)
    takeaway.gap = scaled(frame, 48)
    draw_centred(frame, rows + [takeaway] + after)


# How each kind of slide is drawn: function(frame, deck, point number).
LAYOUTS = {
    "cover": draw_cover,
    "figure": draw_figure_cover,
    "point": draw_point,
    "quote": draw_quote,
    "sheet": draw_sheet,
    "item": draw_list_item,
    "step": draw_step,
    "table": draw_table,
    "closing": draw_closing,
}


def slide_plan(deck):
    """Return the slides to draw, in order, as (kind, point number) pairs."""
    if deck.post_format == "guide":
        return guide_plan(deck)
    plan = [("cover", 0)]
    # The cover and the closing slide always stay; a quote takes one place.
    room = MAX_NEWS_SLIDES - 2
    if deck.figure and deck.artwork:
        # The owner asked for artwork, so it keeps the cover; the figure
        # follows it.
        plan.append(("figure", 0))
        room = room - 1
    elif deck.figure:
        plan = [("figure", 0)]
    if deck.quote:
        room = room - 1
    for number in range(1, min(len(deck.points), room) + 1):
        plan.append(("point", number))
    if deck.quote:
        plan.append(("quote", 0))
    plan.append(("closing", 0))
    return plan


def draw_slide(deck, kind, number, size, place=""):
    """Return the Frame of one slide of the given kind, drawn at size.

    The header holds the handle and place ("02 / 05"); a cover with AI
    artwork has none, as the artwork fills its top.
    """
    frame = new_frame(deck.palette, size[0], size[1])
    if not (kind == "cover" and deck.artwork):
        draw_header(frame, deck.handle, place)
    LAYOUTS[kind](frame, deck, number)
    return frame


def render_slides(deck, width, height):
    """Return every slide as PNG bytes, in order.

    Every slide after the cover shows its place, such as "02 / 05"; the
    cover says "Swipe" instead.
    """
    plan = slide_plan(deck)
    images = []
    for position, (kind, number) in enumerate(plan, start=1):
        place = f"{position:02d} / {len(plan):02d}"
        swipe = ""
        if position == 1:
            place = ""
            swipe = "Swipe \u2192" if len(plan) > 1 else ""
        frame = draw_slide(deck, kind, number, (width, height), place)
        draw_footer(frame, deck.source_name, swipe)
        images.append(to_png_bytes(frame.image))
    return images


def render_share_image(deck, width, height):
    """Return PNG bytes of the one image for single-picture platforms."""
    kind = "cover"
    if deck.post_format == "guide":
        kind, deck = share_slide(deck)
    elif deck.figure:
        kind = "figure"
    frame = draw_slide(deck, kind, 0, (width, height))
    draw_footer(frame, deck.source_name, "")
    return to_png_bytes(frame.image)


def slides_to_pdf(slide_pngs):
    """Return one PDF with a page per slide, for LinkedIn's document posts."""
    pages = []
    for png in slide_pngs:
        pages.append(Image.open(BytesIO(png)).convert("RGB"))
    output = BytesIO()
    pages[0].save(output, format="PDF", save_all=True, append_images=pages[1:])
    return output.getvalue()
