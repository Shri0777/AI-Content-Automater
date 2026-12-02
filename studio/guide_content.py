"""Check a guide's content against its article, in plain code, for free.

A guide is one of four kinds (post_creation.md, "Guides"), and each is
checked its own way. Whatever the article does not back is dropped:

- "sheet": each term (a command, a setting, a name) must be in the article
  exactly. People run these commands on their own computers.
- "list": each item's name must be in the article. A chip's value (such as
  "82.8k" stars or "$0") must be in the article, or use only its numbers.
- "steps": every number in a step must be in the article. Whether the
  step itself is stated there is left to the AI review (studio/prompts.py).
- "compare": every cell must be copied from the article, so each name and
  price in the table is the article's own.

Only the chosen kind keeps its content; the others are emptied.
studio/slide_checks.py then sends a guide with too little left back for a
rewrite.
"""

from studio.text_checks import (
    comparable,
    found_in,
    numbers_in,
    trim_words,
    uses_article_numbers,
)

GUIDE_KINDS = ["list", "sheet", "steps", "compare"]
# A sheet has up to 8 lines a slide over up to 3 slides.
SHEET_LINES_PER_SLIDE = 8
MAX_SHEET_ITEMS = 24
MAX_TERM_LENGTH = 40
MAX_DETAIL_LENGTH = 90
# List items and steps get one slide each: a cover, 8 of them and a closing
# slide make the 10 a guide may have.
MAX_ITEMS = 8
MAX_NAME_LENGTH = 60
MAX_ITEM_DETAIL_LENGTH = 200
MAX_CHIPS = 3
MAX_CHIP_LABEL_LENGTH = 20
MAX_CHIP_VALUE_LENGTH = 24
MAX_CHECKS = 3
MAX_CHECK_LENGTH = 70
# A table has up to 6 rows a slide over up to 2 slides.
TABLE_ROWS_PER_SLIDE = 6
MAX_TABLE_ROWS = 12
MAX_COLUMN_LENGTH = 24
MAX_CELL_LENGTH = 40
# A table cell may be left empty with one of these.
EMPTY_CELLS = ["", "-", "—"]


def grounded_sheet(items, article):
    """Return the sheet lines whose term appears in the article exactly."""
    kept = []
    for item in items or []:
        term = " ".join(item["term"].split()).strip("`")
        if len(term) > MAX_TERM_LENGTH or not found_in(term, article):
            continue
        kept.append(
            {"term": term, "detail": trim_words(item["detail"], MAX_DETAIL_LENGTH)}
        )
        if len(kept) == MAX_SHEET_ITEMS:
            break
    return kept


def grounded_chips(chips, article, article_numbers):
    """Return the chips whose value is in the article or uses its numbers."""
    kept = []
    for chip in (chips or [])[:MAX_CHIPS]:
        value = " ".join(chip["value"].split())
        backed = found_in(value, article)
        if numbers_in(value):
            backed = backed or uses_article_numbers(value, article_numbers)
        if backed and len(value) <= MAX_CHIP_VALUE_LENGTH:
            label = trim_words(chip["label"], MAX_CHIP_LABEL_LENGTH)
            kept.append({"label": label, "value": value})
    return kept


def list_item(item, article, article_numbers):
    """Return a list item checked against the article, or None to drop it."""
    name = " ".join(item["name"].split()).strip("`")
    if len(name) > MAX_NAME_LENGTH or not found_in(name, article):
        return None
    return {
        "name": name,
        "detail": trim_words(item["detail"], MAX_ITEM_DETAIL_LENGTH),
        "chips": grounded_chips(item.get("chips"), article, article_numbers),
        "checks": [],
    }


def step_item(item, article, article_numbers):
    """Return a step whose numbers are all the article's, or None to drop it."""
    checks = []
    for check in (item.get("checks") or [])[:MAX_CHECKS]:
        checks.append(trim_words(check, MAX_CHECK_LENGTH))
    written = " ".join([item["name"], item["detail"], *checks])
    for number in numbers_in(written):
        if number not in article_numbers:
            return None
    return {
        "name": trim_words(item["name"], MAX_NAME_LENGTH),
        "detail": trim_words(item["detail"], MAX_ITEM_DETAIL_LENGTH),
        "chips": [],
        "checks": checks,
    }


def grounded_items(items, kind, article_text):
    """Return the list items or steps the article backs, at most MAX_ITEMS."""
    article = comparable(article_text)
    article_numbers = numbers_in(article_text)
    check = list_item if kind == "list" else step_item
    kept = []
    for item in items or []:
        checked = check(item, article, article_numbers)
        if checked is not None:
            kept.append(checked)
        if len(kept) == MAX_ITEMS:
            break
    return kept


def grounded_row(row, width, article):
    """Return the row cut or padded to width cells, or None if a cell is not
    copied from the article or the first cell (what the row is) is empty."""
    cells = []
    for cell in (list(row) + [""] * width)[:width]:
        cell = " ".join(cell.split())
        if cell not in EMPTY_CELLS and not found_in(cell, article):
            return None
        if len(cell) > MAX_CELL_LENGTH:
            return None
        cells.append(cell)
    if cells[0] in EMPTY_CELLS:
        return None
    return cells


def grounded_table(table, article_text):
    """Return the table with only rows whose every cell is the article's."""
    if not table:
        return {}
    columns = []
    for heading in table["columns"]:
        columns.append(trim_words(heading, MAX_COLUMN_LENGTH))
    article = comparable(article_text)
    rows = []
    for row in table["rows"]:
        checked = grounded_row(row, len(columns), article)
        if checked is not None:
            rows.append(checked)
        if len(rows) == MAX_TABLE_ROWS:
            break
    return {"columns": columns, "rows": rows}


def guide_fields(result, article_text, kind=""):
    """Return a guide's kind (kind, else the one the model chose) and its
    checked content: that kind's sheet, items or table, the others empty."""
    kind = kind or result.get("guide_kind") or "sheet"
    fields = {"guide_kind": kind, "sheet": [], "items": [], "table": {}}
    if kind == "sheet":
        fields["sheet"] = grounded_sheet(result.get("sheet"), comparable(article_text))
    elif kind == "compare":
        fields["table"] = grounded_table(result.get("table"), article_text)
    else:
        fields["items"] = grounded_items(result.get("items"), kind, article_text)
    return fields
