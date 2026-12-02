"""Choose the repositories for a roundup post, and remember which were used.

A roundup is a list guide gathered from several sources instead of one
article: today, a topic's best open-source repositories from GitHub's
search (newsroom/github.py). It is only made for a plan that turned
github_roundups on, for a topic with a GitHub search (a preset's
"github_query", or a user's topic's first search word).

The records are written out as one plain-text "article" from GitHub, so the
writing, review and source link work as for any post; that article is
stored under ROUNDUP_PRESET, which no topic reads, so it is never offered
as news. Each item is still checked against its own record
(studio/roundup_items.py), and ItemUse stops a plan repeating an item.
"""

import hashlib
import uuid

from django.conf import settings
from django.utils import timezone

from core.errors import ProviderError
from newsroom.github import search_page, search_repositories
from newsroom.models import Article, ItemUse
from newsroom.presets import get_preset
from studio.models import GUIDE_FORMATS, Post

# Enough records for the model to choose at least 3 good ones.
MIN_RECORDS = 5
MAX_RECORDS = 12
ROUNDUP_PRESET = "roundups"
ROUNDUP_SOURCE = "GitHub"


def roundup_query(topic):
    """Return the topic's GitHub search, or "" if it has none."""
    return (get_preset(topic.preset) or {}).get("github_query", "")


def found_records(query):
    """Return the records GitHub (or, in demo mode, the demo) has for query;
    [] when GitHub cannot be asked right now."""
    if settings.DEMO_MODE:
        # Imported here: demo/ is only used in demo mode.
        from demo.repositories import demo_repositories

        return demo_repositories(query)
    try:
        return search_repositories(query)
    except ProviderError:
        return []


def unused_records(plan, records):
    """Return the records the plan has not posted about, at most MAX_RECORDS."""
    used = set(ItemUse.objects.filter(plan=plan).values_list("key", flat=True))
    return [record for record in records if record["key"] not in used][:MAX_RECORDS]


def record_lines(number, record):
    """Return one record as the lines the writer and the reviewer read."""
    return [
        f"{number}. {record['full_name']}",
        f"Link: {record['url']}",
        f"What it is: {record['description']}",
        f"Stars: {record['stars']:,} ({short_count(record['stars'])})",
        f"Licence: {record['licence']}",
        f"Language: {record['language']}",
        f"Last updated: {record['pushed_at']:%d %B %Y}",
    ]


def short_count(number):
    """Return a count as people write it on a slide: 950, 12.4k, 165k, 1.2M."""
    for size, letter in [(1_000_000, "M"), (1_000, "k")]:
        if number >= size:
            value = number / size
            text = f"{value:.0f}" if value >= 100 else f"{value:.1f}".rstrip("0")
            return f"{text.rstrip('.')}{letter}"
    return str(number)


def records_text(query, records):
    """Return the records as the roundup's article text."""
    today = timezone.now()
    lines = [
        f'Repositories found by GitHub\'s public search for "{query}" on '
        f"{today:%d %B %Y}, most stars first. Each has an open licence GitHub "
        "recognises and was updated in the last year.",
    ]
    for number, record in enumerate(records, start=1):
        lines.append("")
        lines.extend(record_lines(number, record))
    return "\n".join(lines)


def roundup_article(topic, query, records):
    """Save and return the article a roundup is written from."""
    fingerprint = hashlib.sha256(f"roundup:{uuid.uuid4()}".encode()).hexdigest()
    return Article.objects.create(
        url_hash=fingerprint,
        url=search_page(query),
        title=f"Open-source repositories for {topic.name}, most stars first",
        source_name=ROUNDUP_SOURCE,
        source_tier="primary",
        preset=ROUNDUP_PRESET,
        published_at=timezone.now(),
        text=records_text(query, records),
        text_source="records",
        page_checked=True,
        is_demo=settings.DEMO_MODE,
    )


def choose_roundup(plan, topic):
    """Return (article, records) for a roundup, or None if the plan does not
    make roundups, the topic has no search or too few records are left."""
    query = roundup_query(topic)
    if not plan.github_roundups or not query:
        return None
    records = unused_records(plan, found_records(query))
    if len(records) < MIN_RECORDS:
        return None
    return roundup_article(topic, query, records), records


def roundup_turn(plan):
    """Return True if the plan's next lasting post should be a roundup: its
    last guide or roundup was a guide, or it has made neither yet."""
    last = (
        Post.objects.filter(plan=plan, format__in=GUIDE_FORMATS)
        .exclude(status__in=["skipped", "failed"])
        .order_by("-created_at")
        .values_list("format", flat=True)
        .first()
    )
    return plan.github_roundups and last != "roundup"


def record_item_use(plan, keys):
    """Remember that plan posted about the items with these keys."""
    for key in keys:
        ItemUse.objects.get_or_create(plan=plan, key=key)
