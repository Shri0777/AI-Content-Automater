"""Helpers for the article-selection tests: fake models with fixed ratings
and articles saved straight into the store."""

from datetime import timedelta

from django.utils import timezone

from demo.text_model import DemoTextModel
from newsroom.ingest import url_fingerprint
from newsroom.models import Article
from planning.models import Topic

LONG_TEXT = "A careful report with names, numbers and dates. " * 10


def topic_for(plan, preset):
    """Return a saved topic of plan following preset."""
    return Topic.objects.create(plan=plan, name="Topic", preset=preset)


class FixedRatings(DemoTextModel):
    """A fake model that gives every shortlisted article the same ratings."""

    def __init__(self, relevance, credibility, verifiable):
        super().__init__(None, "")
        self.rating = {
            "relevance": relevance,
            "credibility": credibility,
            "novelty": 3,
            "usefulness": 4,
            "lasting": 2,
            "verifiable": verifiable,
        }
        self.seen = []
        self.calls = 0

    def changed(self, changes):
        """Return this model with some ratings changed, such as {"lasting": 5}."""
        self.rating.update(changes)
        return self

    def score_articles(self, articles, requirements):
        self.seen = list(articles)
        self.calls = self.calls + 1
        ratings = []
        for number in range(1, len(articles) + 1):
            rating = dict(self.rating)
            rating["number"] = number
            ratings.append(rating)
        return ratings


def good_model():
    """A fake model that rates everything good enough for news."""
    return FixedRatings(relevance=4, credibility=4, verifiable=True)


def guide_model():
    """A fake model that rates everything a lasting, useful guide."""
    return FixedRatings(4, 4, True).changed({"lasting": 5})


class RatesHowTosAsGuides(FixedRatings):
    """Rates "How to" articles lasting and useful, and everything else as
    true but forgettable news (not useful enough)."""

    def __init__(self):
        super().__init__(5, 5, True)

    def score_articles(self, articles, requirements):
        ratings = super().score_articles(articles, requirements)
        for rating, article in zip(ratings, articles, strict=True):
            if article.title.startswith("How to"):
                rating.update({"usefulness": 5, "lasting": 5})
            else:
                rating.update({"usefulness": 2, "lasting": 1})
        return ratings


def store(preset, title, hours_ago, text=LONG_TEXT, tier="reputable"):
    """Save an article directly, as ingest would."""
    url = f"https://example.com/{preset}/{title.replace(' ', '-')}"
    return Article.objects.create(
        url_hash=url_fingerprint(url),
        url=url,
        title=title,
        title_key=title.lower(),
        source_name="Example",
        source_tier=tier,
        preset=preset,
        published_at=timezone.now() - timedelta(hours=hours_ago),
        text=text,
        # Tests run in demo mode, which only uses demo articles.
        is_demo=True,
    )


def empty_source_list(preset):
    """Return no sources at all."""
    return []
