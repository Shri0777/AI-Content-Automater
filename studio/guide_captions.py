"""Build a guide's caption in plain code, from parts already checked.

The reference posts (design/reference-posts-plan.md, phase 3) repeat the
list in the caption, one line an item. So for a guide the text model writes
only a hook line and up to 3 hashtags, and this file adds the rest:

    hook line

    1. OBS Studio: records your screen and streams it live
    2. ...

    Save this for later.

    #hashtags (at most 3)

    Source: <source name>, <article link>

    [keywords] (only when the plan asks for them)

The list comes from the guide's items, steps, sheet or table, which
studio/guide_content.py has already checked against the article (a
roundup's items, with their links, studio/roundup_items.py), so the
caption can never list something the slides do not show. Building it again
from a finished caption gives the same caption, so corrections are safe.
"""

import re

from studio.models import GUIDE_FORMATS
from studio.text_checks import trim_words

SAVE_LINE = "Save this for later."
MAX_HOOK_LENGTH = 220
MAX_HASHTAGS = 3
MAX_KEYWORDS = 8
MAX_KEYWORD_LENGTH = 40
# Instagram's caption limit, the shortest of the platforms that take a
# whole caption (X gets a short one, publishing/captions.py).
MAX_CAPTION_LENGTH = 2200
HASHTAG_PATTERN = re.compile(r"#\w*[A-Za-z]\w*")
# Lines of a finished caption that are not part of its hook.
NOT_HOOK = re.compile(r"^(\d+\.\s|source:|\[|#)", re.IGNORECASE)


def hashtags_of(caption):
    """Return the caption's first MAX_HASHTAGS different hashtags."""
    tags = []
    for tag in HASHTAG_PATTERN.findall(caption):
        if tag.lower() not in [kept.lower() for kept in tags]:
            tags.append(tag)
    return tags[:MAX_HASHTAGS]


def hook_of(caption, fallback):
    """Return the caption's first paragraph without hashtags, or fallback."""
    for paragraph in caption.split("\n\n"):
        lines = []
        for line in paragraph.splitlines():
            line = line.strip()
            if line and not NOT_HOOK.match(line) and line != SAVE_LINE:
                lines.append(HASHTAG_PATTERN.sub("", line).strip())
        hook = " ".join(" ".join(lines).split())
        if hook:
            return trim_words(hook, MAX_HOOK_LENGTH)
    return fallback


def row_line(columns, row):
    """Return one table row as "first cell: column: cell; column: cell"."""
    cells = []
    for column, cell in zip(columns[1:], row[1:], strict=False):
        if cell:
            cells.append(f"{column}: {cell}" if column else cell)
    return f"{row[0]}: {'; '.join(cells)}" if cells else row[0]


def named_lines(written):
    """Return (name, what it is) for each item, step, sheet line or row."""
    kind = written.get("guide_kind") or "sheet"
    if kind == "sheet":
        return [(line["term"], line["detail"]) for line in written.get("sheet", [])]
    if kind == "compare":
        table = written.get("table") or {}
        columns = table.get("columns", [])
        return [(row_line(columns, row), "") for row in table.get("rows", [])]
    return [(item["name"], with_link(item)) for item in written.get("items", [])]


def with_link(item):
    """Return an item's detail, then its link without "https://" (a
    roundup's repositories have one, studio/roundup_items.py)."""
    link = item.get("link", "").removeprefix("https://")
    return f"{item['detail']} ({link})" if link else item["detail"]


def numbered_list(lines, with_details):
    """Return the lines numbered from 1, one a line."""
    numbered = []
    for number, (name, detail) in enumerate(lines, start=1):
        name = name.rstrip(" ,;:")
        text = f"{name}: {detail}" if with_details and detail else name
        numbered.append(f"{number}. {text}")
    return "\n".join(numbered)


def guide_caption(written, article, keywords=()):
    """Return the guide's caption: hook, numbered list, save line, hashtags,
    source and (if any) keywords. Details are left out of the list if the
    caption would be longer than MAX_CAPTION_LENGTH."""
    caption = written.get("caption") or ""
    hook = hook_of(caption, written.get("headline", ""))
    ending = [" ".join(hashtags_of(caption))]
    ending.append(f"Source: {article.source_name}, {article.url}")
    if keywords:
        ending.append(f"[{', '.join(keywords)}]")
    lines = named_lines(written)
    for with_details in [True, False]:
        parts = [hook, numbered_list(lines, with_details), SAVE_LINE, *ending]
        text = "\n\n".join([part for part in parts if part])
        if len(text) <= MAX_CAPTION_LENGTH:
            break
    return text


def caption_keywords(topic_name, written):
    """Return search keywords for the caption: the topic's name, then the
    guide's names (up to MAX_KEYWORDS, no repeats)."""
    keywords = []
    candidates = [topic_name] + [name for name, _ in named_lines(written)]
    for candidate in candidates:
        keyword = trim_words(candidate.split(":")[0], MAX_KEYWORD_LENGTH)
        keyword = keyword.rstrip(" ,;:.")
        if keyword and keyword.lower() not in [kept.lower() for kept in keywords]:
            keywords.append(keyword)
    return keywords[:MAX_KEYWORDS]


def post_caption(post, written):
    """Return the caption to save for post: the model's own for news, the
    built one for a guide (with keywords if the plan asks for them)."""
    if post.format not in GUIDE_FORMATS:
        return written["caption"]
    keywords = []
    if post.plan.caption_keywords:
        topic_name = post.topic.name if post.topic else ""
        keywords = caption_keywords(topic_name, written)
    return guide_caption(written, post.article, keywords)
