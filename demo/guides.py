"""The demo model's guides, made from the canned article's own sentences.

Every name, term and table cell is a run of words copied from the article,
so each passes the checks in studio/guide_content.py, as a real model's
answer must. Which kind a demo guide is depends on the article's number
(https://example.com/demo/<topic>/<number>), so demo mode shows them all.
"""

from studio.guide_content import MAX_CELL_LENGTH, MAX_TERM_LENGTH

# The kind of guide made from demo articles 1, 2, 3 (and 4, 5, 6 ...).
DEMO_GUIDE_KINDS = ["list", "steps", "compare", "sheet"]
# A sheet line or item is a sentence's first words and the next few.
TERM_WORDS = 4
DETAIL_WORDS = 10
CELL_WORDS = 4
# What a demo guide's cover counts ("4 steps: ..."), as a real cover must
# (studio/cover_checks.py).
COVER_NOUNS = {"list": "picks", "steps": "steps", "sheet": "lines", "compare": "pairs"}
COVER_TITLE_WORDS = 10
DEMO_NOTE = "(Demo post: written from a template, not by an AI.)"


def sentences_of(text):
    """Return the sentences of text, each ending with a full stop."""
    sentences = []
    for sentence in text.replace("\n", " ").split(". "):
        sentence = sentence.strip().rstrip(".")
        if sentence:
            sentences.append(f"{sentence}.")
    return sentences


def demo_kind(article):
    """Return the guide kind for a demo article, from its number."""
    number = article.url.rstrip("/").rsplit("/", 1)[-1]
    index = int(number) - 1 if number.isdigit() else 0
    return DEMO_GUIDE_KINDS[index % len(DEMO_GUIDE_KINDS)]


def demo_sheet(article):
    """Return reference-sheet lines: each term is the start of a sentence,
    so it appears in the article word for word."""
    sheet = []
    for sentence in sentences_of(article.text):
        if "demo" in sentence.lower():
            # The canned articles end by saying they are demo text.
            continue
        words = sentence.rstrip(".").split()
        term_words = []
        for word in words[:TERM_WORDS]:
            if len(" ".join(term_words + [word])) > MAX_TERM_LENGTH:
                break
            term_words.append(word)
        detail = " ".join(words[len(term_words) : len(term_words) + DETAIL_WORDS])
        if term_words and detail:
            sheet.append({"term": " ".join(term_words), "detail": detail})
    return sheet


def demo_chips(line):
    """Return a chip for the first word with a digit in a sheet line."""
    for word in f"{line['term']} {line['detail']}".split():
        if any(character.isdigit() for character in word):
            return [{"label": "Value", "value": word.strip(",.")}]
    return []


def demo_items(sheet, kind):
    """Return list items or steps made from the sheet lines."""
    items = []
    for line in sheet:
        item = {"name": line["term"], "detail": line["detail"], "chips": []}
        item["checks"] = []
        if kind == "list":
            item["chips"] = demo_chips(line)
        items.append(item)
    return items


def demo_table(sheet):
    """Return a two-column table: how each sentence starts and goes on."""
    rows = []
    for line in sheet:
        cell = " ".join(line["detail"].split()[:CELL_WORDS])
        if len(cell) <= MAX_CELL_LENGTH:
            rows.append([line["term"], cell])
    return {"columns": ["It starts", "And goes on"], "rows": rows}


def demo_cover(article, kind, count):
    """Return a cover that counts what the guide shows: "4 steps: <title>"."""
    title = " ".join(article.title.split()[:COVER_TITLE_WORDS])
    return f"{count} {COVER_NOUNS[kind]}: {title}"


def demo_guide(article):
    """Return a demo guide's kind, its sheet, items or table, a cover that
    counts them and a hook line (studio/guide_captions.py adds the rest)."""
    kind = demo_kind(article)
    sheet = demo_sheet(article)
    fields = {"guide_kind": kind, "sheet": [], "items": [], "table": {}}
    if kind == "sheet":
        fields["sheet"] = sheet
    elif kind == "compare":
        fields["table"] = demo_table(sheet)
    else:
        fields["items"] = demo_items(sheet, kind)
    rows = fields["table"].get("rows", [])
    count = len(fields["sheet"] or fields["items"] or rows)
    fields["headline"] = demo_cover(article, kind, count)
    fields["caption"] = f"{article.title}. {DEMO_NOTE}"
    return fields
