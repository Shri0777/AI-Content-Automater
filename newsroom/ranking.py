"""Choose the best article for a plan: quality gates, then ranking.

The gates, in order (design/system-design.md §7.2):
1. Source policy: only the preset's own sources are read at all, and each
   source has a tier (primary, reputable, aggregator).
2. Freshness: news only uses articles inside the preset's window.
3. Not used by this plan before (the ArticleUse ledger).
4. Enough text: at least MIN_TEXT_CHARACTERS, so the post can be accurate.
5. A cheap score (tier, recency, length, topic words, popularity) picks a
   shortlist, without two copies of the same story.
6. The user's own text model rates the shortlist in one request.

Two kinds of post can come out of it (post_creation.md):
- "news": a fresh article that is relevant, credible, verifiable, really
  new, and useful: it changes something for the reader. True but
  forgettable news is not enough.
- "guide": an article that will still be worth reading in a year (a how-to,
  an explainer), turned into a reference sheet. Evergreen topics, such as
  Linux tips, only make guides. A news topic makes one when no news passes
  and the plan allows it (ContentPlan.evergreen_fallback); then articles of
  any age in the store can be used.

If nothing passes, None is returned and the post is skipped: never filler.
"""

from datetime import timedelta
from difflib import SequenceMatcher

from django.conf import settings

from newsroom.ingest import MIN_TEXT_CHARACTERS
from newsroom.models import Article, ArticleUse
from newsroom.presets import get_preset

SHORTLIST_SIZE = 5
CANDIDATES_CONSIDERED = 200
# Titles at least this similar are treated as the same story.
SAME_STORY_SIMILARITY = 0.8
TIER_POINTS = {"primary": 3, "reputable": 2, "aggregator": 1}
# The lowest rating (out of 5) an article may get for relevance,
# credibility and novelty and still be chosen.
LOWEST_GOOD_RATING = 3
# Usefulness must be clearly high: the reader's job, pay, money, security or
# tools change, or they learn something they can act on.
LOWEST_USEFUL_RATING = 4
# A guide must still be worth reading in a year.
LOWEST_LASTING_RATING = 4
# Words that suggest an article teaches something; they help rank guides.
GUIDE_WORDS = [
    "how to",
    "guide",
    "tutorial",
    "explained",
    "tips",
    "step by step",
    "commands",
    "cheat sheet",
    "beginner",
]
# Which ratings are added up to choose between passing articles.
RATINGS_ADDED = {
    "news": ["relevance", "credibility", "novelty", "usefulness"],
    "guide": ["relevance", "credibility", "usefulness", "lasting"],
}


def candidate_articles(plan, preset, now, any_age=False):
    """Return fresh, unused articles with enough text, newest first.

    plan may be None (a preview), and then nothing counts as used.
    any_age=True also returns old articles, for guides.
    """
    # Demo mode only uses the fictional demo articles; live mode never does.
    articles = Article.objects.filter(preset=preset, is_demo=settings.DEMO_MODE)
    if plan is not None:
        # Compared by address, so a story used under one topic is not used
        # again under another topic of the same plan.
        used = ArticleUse.objects.filter(plan=plan).values("article__url_hash")
        articles = articles.exclude(url_hash__in=used)
    freshness_hours = get_preset(preset)["freshness_hours"]
    if freshness_hours > 0 and not any_age:
        articles = articles.filter(
            published_at__gte=now - timedelta(hours=freshness_hours)
        )
    newest = articles.order_by("-published_at")[:CANDIDATES_CONSIDERED]
    return [article for article in newest if len(article.text) >= MIN_TEXT_CHARACTERS]


def wanted_words(plan, preset, topic_name):
    """Return the words that show an article is on topic (lower case)."""
    words = list(get_preset(preset)["keywords"])
    requirements = ""
    if plan is not None:
        requirements = plan.requirements
    for word in f"{requirements} {topic_name}".lower().split():
        word = word.strip(".,;:!?()\"'")
        if len(word) >= 4:
            words.append(word)
    return words


def score_article(article, words, preset, now, for_guide=False):
    """Return a cheap score: higher is better. Each part adds at most 3.

    For a guide, recency does not count and teaching words do.
    """
    score = TIER_POINTS.get(article.source_tier, 1)
    freshness_hours = get_preset(preset)["freshness_hours"]
    if freshness_hours > 0 and not for_guide:
        age_hours = (now - article.published_at).total_seconds() / 3600
        score = score + 2 * max(0, 1 - age_hours / freshness_hours)
    score = score + min(len(article.text), 4500) / 1500
    searched = f"{article.title} {article.text[:3000]}".lower()
    if for_guide:
        score = score + min(count_found(GUIDE_WORDS, searched), 3)
    score = score + min(count_found(words, searched), 3)
    return score + min(article.popularity, 300) / 100


def count_found(words, text):
    """Return how many of words appear in text."""
    hits = 0
    for word in words:
        if word in text:
            hits = hits + 1
    return hits


def same_story(first, second):
    """Return True if two articles' titles describe the same story."""
    ratio = SequenceMatcher(None, first.title_key, second.title_key).ratio()
    return ratio >= SAME_STORY_SIMILARITY


def make_shortlist(plan, preset, topic_name, now):
    """Return the best SHORTLIST_SIZE fresh candidates for news, one per story."""
    words = wanted_words(plan, preset, topic_name)
    scored = []
    for article in candidate_articles(plan, preset, now):
        scored.append((score_article(article, words, preset, now), article))
    return one_per_story(scored)


def make_guide_shortlist(plan, preset, topic_name, now, leave_out=()):
    """Return the best SHORTLIST_SIZE candidates of any age for a guide.

    leave_out lists articles already rated, which are not offered again.
    """
    words = wanted_words(plan, preset, topic_name)
    left_out = [article.id for article in leave_out]
    scored = []
    for article in candidate_articles(plan, preset, now, any_age=True):
        if article.id not in left_out:
            score = score_article(article, words, preset, now, for_guide=True)
            scored.append((score, article))
    return one_per_story(scored)


def one_per_story(scored):
    """Return the best-scored articles, at most SHORTLIST_SIZE, one per story.

    scored is a list of (score, article) pairs.
    """
    scored.sort(key=sort_by_score, reverse=True)
    shortlist = []
    for _, article in scored:
        is_repeat = False
        for chosen in shortlist:
            if same_story(article, chosen):
                is_repeat = True
        if not is_repeat:
            shortlist.append(article)
        if len(shortlist) == SHORTLIST_SIZE:
            break
    return shortlist


def sort_by_score(pair):
    """Return the score part of a (score, article) pair, for sorting."""
    return pair[0]


def is_good_news(rating):
    """Return True if the model rated an article worth a news post.

    Relevant, credible, new and verifiable is not enough: it must also be
    clearly useful to the reader.
    """
    return (
        rating["relevance"] >= LOWEST_GOOD_RATING
        and rating["credibility"] >= LOWEST_GOOD_RATING
        and rating["novelty"] >= LOWEST_GOOD_RATING
        and rating["usefulness"] >= LOWEST_USEFUL_RATING
        and rating["verifiable"]
    )


def is_good_guide(rating):
    """Return True if the model rated an article worth a guide: useful and
    still worth reading in a year, as well as relevant and credible."""
    return (
        rating["relevance"] >= LOWEST_GOOD_RATING
        and rating["credibility"] >= LOWEST_GOOD_RATING
        and rating["usefulness"] >= LOWEST_USEFUL_RATING
        and rating["lasting"] >= LOWEST_LASTING_RATING
        and rating["verifiable"]
    )


GATES = {"news": is_good_news, "guide": is_good_guide}


def best_rated(shortlist, ratings, post_format="news"):
    """Return the shortlisted article with the best passing rating, or None.

    post_format ("news" or "guide") decides which gate and ratings count.
    """
    best_article = None
    best_total = 0
    for rating in ratings:
        number = rating["number"]
        if number < 1 or number > len(shortlist):
            continue
        if not GATES[post_format](rating):
            continue
        total = 0
        for name in RATINGS_ADDED[post_format]:
            total = total + rating[name]
        if total > best_total:
            best_article = shortlist[number - 1]
            best_total = total
    return best_article
