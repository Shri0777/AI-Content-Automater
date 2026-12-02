"""Check a roundup's items against their own records, in plain code.

A roundup (newsroom/roundups.py) is written from several records, one per
repository. The writer picks the repositories and says in one line what
each does; then, for every item:

- its name must be one record's full name ("ollama/ollama"), or a name only
  one record has ("ollama"); otherwise the item is dropped, and so is a
  second item about the same record;
- every number in its line must be in that item's own record, not just
  somewhere among all the records;
- its proof chips (stars, licence, language) are copied from its record,
  never written by the model, so they are exactly what GitHub said.

What is left is a "list" guide, drawn and captioned like any other
(studio/guide_slides.py, studio/guide_captions.py); each item also keeps
its link for the caption.
"""

from newsroom.roundups import record_item_use, record_lines, short_count
from studio.guide_content import MAX_ITEM_DETAIL_LENGTH, MAX_ITEMS
from studio.post_items import PostItem
from studio.text_checks import comparable, numbers_in, trim_words

# The facts a record and a PostItem share (newsroom/github.py).
RECORD_FIELDS = ["full_name", "url", "description", "stars", "licence"]
RECORD_FIELDS += ["language", "pushed_at"]


def save_records(post, records):
    """Save the records a roundup post may use, once."""
    if not records or post.source_items.exists():
        return
    items = []
    for position, record in enumerate(records, start=1):
        item = PostItem(post=post, position=position, key=record["key"])
        item.name = record["name"]
        for field in RECORD_FIELDS:
            setattr(item, field, record[field])
        items.append(item)
    PostItem.objects.bulk_create(items)


def as_record(item):
    """Return a PostItem's facts as the record dict newsroom/roundups.py uses."""
    return {field: getattr(item, field) for field in RECORD_FIELDS}


def matching_record(name, records):
    """Return the record name means, or None if it means none or several."""
    wanted = comparable(name).strip("`@ ")
    for record in records:
        if comparable(record.full_name) == wanted:
            return record
    named = [record for record in records if comparable(record.name) == wanted]
    if len(named) == 1:
        return named[0]
    return None


def record_chips(record):
    """Return the proof chips of a record: its stars, licence and language."""
    return [
        {"label": "Stars", "value": short_count(record.stars)},
        {"label": "Licence", "value": record.licence},
        {"label": "Language", "value": record.language},
    ]


def roundup_item(item, record):
    """Return the item checked against its own record, or None to drop it."""
    # The record's facts, without the "1." it is numbered with in the article.
    facts = record_lines(1, as_record(record))[1:]
    record_numbers = numbers_in("\n".join(facts))
    for number in numbers_in(item["detail"]):
        if number not in record_numbers:
            return None
    return {
        "name": record.name,
        "detail": trim_words(item["detail"], MAX_ITEM_DETAIL_LENGTH),
        "chips": record_chips(record),
        "checks": [],
        "link": record.url,
    }


def checked_items(items, records):
    """Return the items their own records back, one per record, in order."""
    kept = []
    used = set()
    for item in items or []:
        record = matching_record(item["name"], records)
        if record is None or record.key in used:
            continue
        checked = roundup_item(item, record)
        if checked is not None:
            kept.append(checked)
            used.add(record.key)
        if len(kept) == MAX_ITEMS:
            break
    return kept, used


def checked_content(post, written):
    """Return a post's written content, its items checked if it is a roundup."""
    if post.format != "roundup":
        return written
    return checked_roundup(post, written)


def checked_roundup(post, written):
    """Return a roundup's content with only the items its records back, as
    a "list" guide, and remember which items the plan has now used."""
    records = list(post.source_items.all())
    items, used = checked_items(written.get("items"), records)
    record_item_use(post.plan, sorted(used))
    return {**written, "guide_kind": "list", "sheet": [], "table": {}, "items": items}
