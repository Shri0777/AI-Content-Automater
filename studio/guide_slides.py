"""A guide's slides, laid out by its kind (post_creation.md, "Guides").

A guide may have up to MAX_GUIDE_SLIDES slides: its length is its content.

    list:    cover -> one slide per item (number, name, what it is, chips)
    steps:   cover -> one slide per step ("STEP 1", what to do, how, checks)
    sheet:   cover -> numbered lines, 8 a slide, over up to 3 slides
    compare: cover -> a table, 6 rows a slide, over up to 2 slides

Up to MAX_GUIDE_TIPS tips follow while there is room, then the closing
slide. Item and step slides start at the same height, so the words stay in
place as people swipe. If even the smallest sizes do not fit, the words end
with "…" rather than running over the footer.
"""

from dataclasses import replace

from studio.guide_content import SHEET_LINES_PER_SLIDE, TABLE_ROWS_PER_SLIDE
from studio.item_parts import checks_height, chips_height, draw_checks, draw_chips
from studio.slide_parts import (
    TextStyle,
    draw_rows,
    make_row,
    room_left,
    rows_height,
    scaled,
    small_row,
)

MAX_GUIDE_SLIDES = 10
MAX_GUIDE_TIPS = 2
# Item and step slides start this far below the header, as tips do.
ITEM_TOP = 150
NUMERAL_SIZES = [150]
NAME_SIZES = [88, 78, 68, 60, 52]
DETAIL_SIZES = [52, 48, 44, 40]
STEP_LABEL_SIZES = [44]
# Every size is shrunk to these percentages in turn until the slide fits.
SHRINK = [100, 88, 76, 64]


def pages(count, per_slide):
    """Return how many slides count lines need at per_slide a slide."""
    return (count + per_slide - 1) // per_slide


def numbered(layout, count):
    """Return count slides of one layout, numbered from 1."""
    slides = []
    for number in range(1, count + 1):
        slides.append((layout, number))
    return slides


def content_slides(deck):
    """Return the slides between the cover and the tips, by guide kind."""
    kind = deck.guide_kind or "sheet"
    if kind == "list":
        return numbered("item", len(deck.items))
    if kind == "steps":
        return numbered("step", len(deck.items))
    if kind == "compare":
        rows = deck.table.get("rows", [])
        return numbered("table", pages(len(rows), TABLE_ROWS_PER_SLIDE))
    return numbered("sheet", pages(len(deck.sheet), SHEET_LINES_PER_SLIDE))


def guide_plan(deck):
    """Return a guide's slides: cover, its kind's slides, tips, closing."""
    plan = [("cover", 0)] + content_slides(deck)[: MAX_GUIDE_SLIDES - 2]
    room = MAX_GUIDE_SLIDES - len(plan) - 1
    for number in range(1, min(len(deck.points), MAX_GUIDE_TIPS, room) + 1):
        plan.append(("point", number))
    plan.append(("closing", 0))
    return plan


def share_slide(deck):
    """Return (kind, deck) of a guide's one image for single-picture
    platforms: its table or sheet, or its items listed as a sheet."""
    kind = deck.guide_kind or "sheet"
    if kind == "compare" and deck.table.get("rows"):
        return "table", deck
    if kind in ["list", "steps"] and deck.items:
        index = []
        for item in deck.items:
            index.append({"term": item["name"], "detail": item["detail"]})
        return "sheet", replace(deck, sheet=index)
    if deck.sheet:
        return "sheet", deck
    return "cover", deck


def shrunk(sizes, percent):
    """Return design sizes shrunk to percent."""
    result = []
    for size in sizes:
        result.append(max(20, size * percent // 100))
    return result


def item_rows(frame, deck, label, item, percent):
    """Return the rows of an item or step slide: the guide's headline, the
    label (text and sizes: a big number, or "STEP 1"), the name and the
    detail."""
    palette = frame.palette
    unlimited = frame.image.height
    rows = [small_row(frame, deck.headline, palette.muted, gap=16)]
    text, sizes = label
    style = TextStyle(shrunk(sizes, percent), palette.accent, bold=True)
    rows.append(make_row(frame, text, style, (1, unlimited)))
    rows[-1].gap = scaled(frame, 12)
    style = TextStyle(shrunk(NAME_SIZES, percent), palette.text, bold=True)
    rows.append(make_row(frame, item["name"], style, (3, unlimited)))
    rows[-1].gap = scaled(frame, 28)
    style = TextStyle(shrunk(DETAIL_SIZES, percent), palette.text)
    rows.append(make_row(frame, item["detail"], style, (6, unlimited)))
    rows[-1].gap = scaled(frame, 40)
    return rows


def draw_item_slide(frame, deck, label, item):
    """Draw an item or step from ITEM_TOP, shrinking until it all fits."""
    frame.top = frame.top + scaled(frame, ITEM_TOP)
    for percent in SHRINK:
        rows = item_rows(frame, deck, label, item, percent)
        extra = chips_height(frame, item.get("chips", []), percent)
        extra = extra + checks_height(frame, item.get("checks", []), percent)
        if rows_height(rows) + extra <= room_left(frame, []):
            break
    y = draw_rows(frame, rows, frame.top)
    chips = item.get("chips", [])
    draw_chips(frame, chips, y, percent)
    draw_checks(
        frame, item.get("checks", []), y + chips_height(frame, chips, percent), percent
    )


def draw_list_item(frame, deck, number):
    """Draw one item of a list guide: its number, name, detail and chips."""
    label = (f"{number:02d}", NUMERAL_SIZES)
    draw_item_slide(frame, deck, label, deck.items[number - 1])


def draw_step(frame, deck, number):
    """Draw one step of a steps guide: "STEP 1", what to do, how, checks."""
    label = (f"STEP {number}", STEP_LABEL_SIZES)
    draw_item_slide(frame, deck, label, deck.items[number - 1])
