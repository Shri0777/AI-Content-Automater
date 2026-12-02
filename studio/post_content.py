"""Turn a text model's answer into a post's content, checked against the article.

Some checks need no AI at all, so they are done here in plain code, every
time, for free:
- A quote must appear word for word in the article, or it is dropped.
- A figure must use numbers that appear in the article, or it is dropped.
- A guide's sheet, items or table are checked by studio/guide_content.py.
- Text is shortened at a word boundary, never in the middle of a word.

studio/slide_checks.py then checks that no slide holds too many words.

The limits follow post_creation.md: a news slide is read in about two
seconds.
"""

from studio.guide_content import guide_fields
from studio.models import GUIDE_FORMATS
from studio.text_checks import (
    comparable,
    numbers_in,
    trim_words,
    uses_article_numbers,
    word_count,
)

MAX_HEADLINE_LENGTH = 90
MAX_SUBHEAD_LENGTH = 60
MAX_POINTS = 5
MAX_POINT_LENGTH = 220
MAX_TAKEAWAY_LENGTH = 200
# Openers post_creation.md forbids; removed even if the model uses them.
FILLER_OPENERS = ["quick tip:", "breaking:", "did you know:", "here's"]
# A roundup is always a list; studio/roundup_items.py then checks each item
# against its own record.
FIXED_GUIDE_KINDS = {"roundup": "list"}
# A quote shorter than this says too little to earn its own slide.
MIN_QUOTE_WORDS = 6


def without_filler(headline):
    """Return the headline without a filler opener such as "Quick tip:"."""
    for opener in FILLER_OPENERS:
        if headline.lower().startswith(opener):
            return headline[len(opener) :].strip()
    return headline.strip()


def grounded_bars(bars, article_numbers):
    """Return the two comparison bars if both use the article's numbers."""
    if not bars or len(bars) != 2:
        return []
    kept = []
    for bar in bars:
        if not uses_article_numbers(bar["display"], article_numbers):
            return []
        kept.append(
            {
                "label": trim_words(bar["label"], 40),
                "amount": float(bar["amount"]),
                "display": bar["display"].strip(),
            }
        )
    return kept


def grounded_figure(figure, article_text):
    """Return the figure if its number is in the article, else {}."""
    if not figure:
        return {}
    article_numbers = numbers_in(article_text)
    if not uses_article_numbers(figure["value"], article_numbers):
        return {}
    return {
        "value": figure["value"].strip(),
        "label": trim_words(figure["label"], 140),
        "compare": grounded_bars(figure.get("compare"), article_numbers),
    }


def grounded_quote(quote, article_text):
    """Return the quote if it is copied word for word from the article, else {}."""
    if not quote:
        return {}
    words = comparable(quote["text"]).strip("\"' ").rstrip(".,;:!?")
    article = comparable(article_text)
    if word_count(words) < MIN_QUOTE_WORDS or words not in article:
        return {}
    speaker = quote["speaker"].strip()
    name = comparable(speaker.split(",")[0])
    if name and name not in article:
        return {}
    return {"text": quote["text"].strip().strip('"“” '), "speaker": speaker}


def clean_points(points):
    """Return up to MAX_POINTS non-empty points, each shortened at a word."""
    cleaned = []
    for point in points[:MAX_POINTS]:
        if point.strip():
            cleaned.append(trim_words(point, MAX_POINT_LENGTH))
    return cleaned


def finished_post(result, article, post_format="news"):
    """Return the post's content, checked against the article it came from.

    A guide has its kind and that kind's sheet, items or table, and no
    figure or quote; news has none of a guide's parts.
    """
    caption = result["caption"]
    if article.url not in caption:
        caption = f"{caption}\n\nSource: {article.source_name}, {article.url}"
    article_text = f"{article.title}\n{article.text}"
    headline = without_filler(result["headline"])
    content = {
        "headline": trim_words(headline, MAX_HEADLINE_LENGTH),
        "subhead": trim_words(result.get("subhead") or "", MAX_SUBHEAD_LENGTH),
        "points": clean_points(result.get("points", [])),
        "figure": grounded_figure(result.get("figure"), article_text),
        "quote": grounded_quote(result.get("quote"), article_text),
        "takeaway": trim_words(result.get("takeaway") or "", MAX_TAKEAWAY_LENGTH),
        "guide_kind": "",
        "sheet": [],
        "items": [],
        "table": {},
        "caption": caption,
    }
    if post_format in GUIDE_FORMATS:
        kind = FIXED_GUIDE_KINDS.get(post_format, "")
        content.update(guide_fields(result, article_text, kind))
        content["figure"] = {}
        content["quote"] = {}
    return content
