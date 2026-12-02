"""A guide's reference sheet: the slides people save.

Each line is a number and a term (a command, a setting, a name, copied from
the article) in the accent colour, with what it does below it. A sheet has
up to 8 lines a slide, and the numbers carry on from one slide to the next.
The sizes shrink until every line fits; if even the smallest do not, the
last lines are left out rather than running over the footer.
"""

from studio.guide_content import SHEET_LINES_PER_SLIDE
from studio.slide_parts import (
    TextStyle,
    draw_centred,
    draw_rows,
    make_row,
    room_left,
    rows_height,
    scaled,
    small_row,
)

# A line's term and detail sizes, tried biggest first until all fit.
SHEET_SIZES = [
    (72, 50),
    (64, 46),
    (58, 44),
    (52, 40),
    (46, 36),
    (42, 34),
    (38, 32),
    (34, 30),
    (30, 28),
]


def sheet_rows(frame, sheet, sizes):
    """Return the rows of a reference sheet: each numbered term, then its
    detail. sheet is a list of (number, line) pairs."""
    term_size, detail_size = sizes
    term_style = TextStyle([term_size], frame.palette.accent, bold=True)
    detail_style = TextStyle([detail_size], frame.palette.text)
    unlimited = (2, frame.image.height)
    rows = []
    for number, item in sheet:
        text = f"{number:02d}  {item['term']}"
        term = make_row(frame, text, term_style, unlimited)
        term.gap = scaled(frame, 6)
        detail = make_row(frame, item["detail"], detail_style, unlimited)
        detail.gap = scaled(frame, 30)
        rows = rows + [term, detail]
    return rows


def fitting_sheet_rows(frame, sheet, room, sizes_list):
    """Return the sheet's rows in the biggest of sizes_list that fit room.

    If even the smallest sizes do not fit, the last lines are left out
    rather than running over the footer.
    """
    while sheet:
        for sizes in sizes_list:
            rows = sheet_rows(frame, sheet, sizes)
            if rows_height(rows) <= room:
                return rows
        sheet = sheet[:-1]
    return []


def page_sizes(frame, deck, room):
    """Return the sheet sizes no bigger than the full first page's, so every
    page of a long sheet uses the same type."""
    first_page = list(enumerate(deck.sheet[:SHEET_LINES_PER_SLIDE], start=1))
    for index, sizes in enumerate(SHEET_SIZES):
        if rows_height(sheet_rows(frame, first_page, sizes)) <= room:
            return SHEET_SIZES[index:]
    return SHEET_SIZES[-1:]


def draw_sheet(frame, deck, number):
    """Draw page number (1 for the first) of a guide's reference sheet:
    each numbered term in the accent colour with what it does below it."""
    start = (max(1, number) - 1) * SHEET_LINES_PER_SLIDE
    lines = deck.sheet[start : start + SHEET_LINES_PER_SLIDE]
    sheet = list(enumerate(lines, start=start + 1))
    title = small_row(frame, deck.headline, frame.palette.muted, gap=36)
    room = room_left(frame, [title])
    rows = fitting_sheet_rows(frame, sheet, room, page_sizes(frame, deck, room))
    if len(deck.sheet) > SHEET_LINES_PER_SLIDE:
        # Pages of one sheet start at the same height, so lines line up.
        draw_rows(frame, [title] + rows, frame.top)
    else:
        draw_centred(frame, [title] + rows)
