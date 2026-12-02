"""A "compare" guide's table: options side by side, such as paid and free.

The column headings are in the accent colour, each row's first cell (what
the row is) in bold, with a thin line between rows. Up to
TABLE_ROWS_PER_SLIDE rows fit a slide; a longer table continues on the next
slide (studio/guide_slides.py). The sizes shrink until every row fits; if
even the smallest do not, the last rows are left out rather than running
over the footer.
"""

from studio.guide_content import TABLE_ROWS_PER_SLIDE
from studio.posters import fit_lines, font_of, line_height, wrap_text
from studio.slide_parts import draw_rows, room_left, scaled, small_row, text_width

# Heading and cell sizes, tried biggest first until the table fits.
TABLE_SIZES = [(36, 46), (34, 42), (32, 38), (30, 34), (28, 30), (26, 28)]
MAX_CELL_LINES = 3
COLUMN_GAP = 28
# Space above and below the line between two rows.
ROW_PADDING = 22


def column_width(frame, count):
    """Return the width of one of count columns, the gaps taken out."""
    gaps = scaled(frame, COLUMN_GAP) * (count - 1)
    return (text_width(frame) - gaps) // count


def tallest(cells):
    """Return the number of lines of a row's tallest cell."""
    most = 1
    for lines in cells:
        most = max(most, len(lines))
    return most


def wrapped_row(frame, cells, fonts):
    """Return each cell's lines (at most MAX_CELL_LINES): the first cell in
    fonts[0], the others in fonts[1]."""
    width = column_width(frame, len(cells))
    wrapped = []
    for index, cell in enumerate(cells):
        font = fonts[0] if index == 0 else fonts[1]
        lines = wrap_text(frame.draw, cell or "—", font, width)
        wrapped.append(fit_lines(frame.draw, lines, font, width, MAX_CELL_LINES))
    return wrapped


def laid_out_table(frame, table, rows, sizes):
    """Return (heading font, cell fonts, heading lines, row lines, height)."""
    heading_size, cell_size = sizes
    heading_font = font_of(scaled(frame, heading_size), True)
    cell_size = scaled(frame, cell_size)
    fonts = (font_of(cell_size, True), font_of(cell_size))
    headings = wrapped_row(frame, table["columns"], (heading_font, heading_font))
    height = tallest(headings) * line_height(heading_font)
    laid_rows = []
    for row in rows:
        cells = wrapped_row(frame, row, fonts)
        laid_rows.append(cells)
        height = height + 2 * scaled(frame, ROW_PADDING)
        height = height + tallest(cells) * line_height(fonts[1])
    return heading_font, fonts, headings, laid_rows, height


def fitting_table(frame, table, rows, room):
    """Return the table laid out in the biggest sizes that fit room, never
    bigger than the first page's (so every page uses the same type), leaving
    out the last rows if even the smallest sizes do not fit."""
    first_page = table["rows"][:TABLE_ROWS_PER_SLIDE]
    sizes_list = TABLE_SIZES[-1:]
    for index, sizes in enumerate(TABLE_SIZES):
        if laid_out_table(frame, table, first_page, sizes)[-1] <= room:
            sizes_list = TABLE_SIZES[index:]
            break
    while rows:
        for sizes in sizes_list:
            layout = laid_out_table(frame, table, rows, sizes)
            if layout[-1] <= room:
                return layout
        rows = rows[:-1]
    return laid_out_table(frame, table, [], TABLE_SIZES[-1])


def draw_cells(frame, cells, fonts, top, colour):
    """Draw one row's cells side by side from top; return the y below them."""
    width = column_width(frame, len(cells))
    gap = scaled(frame, COLUMN_GAP)
    bottom = top
    for index, lines in enumerate(cells):
        font = fonts[0] if index == 0 else fonts[1]
        x = frame.margin + index * (width + gap)
        y = top
        for line in lines:
            frame.draw.text((x, y), line, font=font, fill=colour)
            y = y + line_height(font)
        bottom = max(bottom, y)
    return bottom


def draw_rule(frame, y):
    """Draw a thin muted line across the text area at y."""
    right = frame.image.width - frame.margin
    width = max(1, frame.image.width * 2 // 1080)
    frame.draw.line((frame.margin, y, right, y), fill=frame.palette.muted, width=width)


def draw_table(frame, deck, number):
    """Draw page number (1 for the first) of a compare guide's table."""
    page = max(1, number)
    start = (page - 1) * TABLE_ROWS_PER_SLIDE
    rows = deck.table["rows"][start : start + TABLE_ROWS_PER_SLIDE]
    palette = frame.palette
    title = small_row(frame, deck.headline, palette.muted, gap=36)
    room = room_left(frame, [title])
    heading_font, fonts, headings, laid_rows, height = fitting_table(
        frame, deck.table, rows, room
    )
    top = frame.top + max(0, (room - height) // 2)
    if len(deck.table["rows"]) > TABLE_ROWS_PER_SLIDE:
        # Pages of one table start at the same height.
        top = frame.top
    y = draw_rows(frame, [title], top)
    headings_fonts = (heading_font, heading_font)
    y = draw_cells(frame, headings, headings_fonts, y, palette.accent)
    padding = scaled(frame, ROW_PADDING)
    for cells in laid_rows:
        draw_rule(frame, y + padding)
        y = draw_cells(frame, cells, fonts, y + 2 * padding, palette.text)
