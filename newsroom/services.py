"""Choose an article for a post, preview a topic, and remember what was used.

Articles come from the shared store, which newsroom/ingest.py fills. If a
topic's sources were not read in the last 30 minutes, they are read first.
When a source is over its daily budget or down, the plan simply uses the
articles already stored.
"""

from dataclasses import dataclass, field

from django.utils import timezone

from core.errors import AppError
from newsroom.ingest import ensure_recent_ingest
from newsroom.models import ArticleUse
from newsroom.presets import TOPIC_PRESETS, get_preset
from newsroom.ranking import best_rated, make_guide_shortlist, make_shortlist
from newsroom.roundups import choose_roundup, roundup_turn
from planning.custom_topics import requirements_for
from quotas.services import use_daily_quota


class UnknownPreset(AppError):
    """Raised for a topic preset that does not exist."""

    status = 400
    code = "unknown_preset"
    title = "Unknown topic"


@dataclass
class Choice:
    """What a post is made from: the article, its format (news, guide or
    roundup) and, for a roundup, the records of its items."""

    article: object
    format: str
    records: list = field(default_factory=list)


def pick_article(plan, topic, text_model):
    """Return the Choice for the topic's next post, or None if nothing passes.

    text_model is the plan owner's own model; it rates each shortlist.
    Evergreen topics make guides (or roundups). A news topic makes news;
    when no news is good enough and the plan allows it, it makes a guide or
    a roundup instead.
    """
    ensure_recent_ingest(topic.preset)
    shortlist = []
    ratings = []
    if get_preset(topic.preset)["kind"] != "evergreen":
        shortlist = make_shortlist(plan, topic.preset, topic.name, timezone.now())
        if shortlist:
            ratings = text_model.score_articles(
                shortlist, requirements_for(plan, topic)
            )
            article = best_rated(shortlist, ratings, "news")
            if article is not None:
                return Choice(article, "news")
        if not plan.evergreen_fallback:
            return None
    return choose_lasting(plan, topic, text_model, shortlist, ratings)


def choose_lasting(plan, topic, text_model, shortlist, ratings):
    """Return a guide or a roundup Choice, or None if neither passes.

    A plan that makes roundups takes turns: a roundup after a guide, a guide
    after a roundup, each falling back to the other.
    """
    makers = [choose_article_guide, choose_roundup_post]
    if roundup_turn(plan):
        makers.reverse()
    for maker in makers:
        choice = maker(plan, topic, text_model, shortlist, ratings)
        if choice is not None:
            return choice
    return None


def choose_article_guide(plan, topic, text_model, shortlist, ratings):
    """Return a guide Choice from an article already rated, or else from a
    new shortlist of articles of any age; None if none passes."""
    article = best_rated(shortlist, ratings, "guide")
    if article is not None:
        return Choice(article, "guide")
    return choose_guide(plan, topic, text_model, leave_out=shortlist)


def choose_roundup_post(plan, topic, text_model, shortlist, ratings):
    """Return a roundup Choice (newsroom/roundups.py), or None."""
    found = choose_roundup(plan, topic)
    if found is None:
        return None
    article, records = found
    return Choice(article, "roundup", records)


def choose_guide(plan, topic, text_model, leave_out=()):
    """Shortlist articles of any age for a guide, have them rated, and return
    the Choice of the best that passes, or None.

    leave_out lists articles already rated, which are not offered again.
    """
    now = timezone.now()
    shortlist = make_guide_shortlist(plan, topic.preset, topic.name, now, leave_out)
    if not shortlist:
        return None
    ratings = text_model.score_articles(shortlist, requirements_for(plan, topic))
    article = best_rated(shortlist, ratings, "guide")
    if article is None:
        return None
    return Choice(article, "guide")


def record_article_use(plan, article):
    """Remember that plan used article, so it is not picked again."""
    ArticleUse.objects.get_or_create(plan=plan, article=article)


def preview_topic(user, preset):
    """Return the best articles stored for a preset right now (no AI rating).

    Counts towards the user's daily news-preview limit.
    """
    if preset not in TOPIC_PRESETS:
        raise UnknownPreset(f"'{preset}' is not a topic preset.")
    use_daily_quota(user, "news_previews_per_day")
    ensure_recent_ingest(preset)
    label = TOPIC_PRESETS[preset]["label"]
    return make_shortlist(None, preset, label, timezone.now())
