"""Choosing an article for a plan's topic: the quality gates in order."""

import pytest
from django.utils import timezone

from core.errors import ProviderError
from credentials.services import save_credential
from demo.news_source import DemoNewsSource
from demo.text_model import DemoTextModel
from newsroom.models import Article
from newsroom.ranking import make_shortlist
from newsroom.services import pick_article, record_article_use
from newsroom.tests.selection import FixedRatings, good_model, store, topic_for
from notifications.models import Notification
from studio.models import Post
from studio.runner import run_stage


def test_an_article_from_the_demo_source_is_picked(plan):
    choice = pick_article(plan, topic_for(plan, "ai_news"), good_model())

    assert choice.article.preset == "ai_news"
    assert choice.format == "news"


def test_a_plan_never_gets_the_same_article_twice(plan):
    topic = topic_for(plan, "ai_news")
    titles = []
    for _ in range(3):
        article = pick_article(plan, topic, good_model()).article
        record_article_use(plan, article)
        titles.append(article.title)

    assert len(set(titles)) == 3
    assert pick_article(plan, topic, good_model()) is None


def test_articles_are_stored_once_however_often_sources_are_read(plan, settings):
    topic = topic_for(plan, "layoffs")
    pick_article(plan, topic, good_model())
    Article.objects.update(fetched_at=timezone.now())
    pick_article(plan, topic, good_model())

    assert Article.objects.filter(preset="layoffs").count() == 3


def test_old_news_is_not_used(plan, no_sources):
    store("ai_news", "Old story", hours_ago=14 * 24)

    assert pick_article(plan, topic_for(plan, "ai_news"), good_model()) is None


def test_an_article_with_too_little_text_is_not_used(plan, no_sources):
    store("ai_news", "Only a headline", hours_ago=1, text="Too short to check.")

    assert pick_article(plan, topic_for(plan, "ai_news"), good_model()) is None


@pytest.mark.parametrize(
    "relevance, credibility, verifiable",
    [(2, 5, True), (5, 2, True), (5, 5, False)],
)
def test_nothing_is_picked_unless_the_model_rates_it_good_enough(
    plan, no_sources, relevance, credibility, verifiable
):
    store("ai_news", "A story", hours_ago=1)
    model = FixedRatings(relevance, credibility, verifiable)

    assert pick_article(plan, topic_for(plan, "ai_news"), model) is None


def test_the_same_story_from_two_outlets_is_shortlisted_once(plan, no_sources):
    store("ai_news", "big lab releases new model today", hours_ago=1)
    store("ai_news", "big lab releases a new model today", hours_ago=2)
    store("ai_news", "chip maker reports record quarter", hours_ago=3)

    shortlist = make_shortlist(plan, "ai_news", "AI", timezone.now())

    assert len(shortlist) == 2


def test_a_trusted_on_topic_article_ranks_above_an_aggregated_one(plan, no_sources):
    store("ai_news", "random link roundup", hours_ago=1, tier="aggregator")
    on_topic = store("ai_news", "new llm model from openai", hours_ago=2)

    shortlist = make_shortlist(plan, "ai_news", "AI", timezone.now())

    assert shortlist[0] == on_topic


class BrokenSource(DemoNewsSource):
    """A source that is always down."""

    def fetch_articles(self, preset):
        raise ProviderError("The source is down.")


def test_a_failing_source_is_skipped(plan, monkeypatch):
    def broken_then_working(preset):
        return [BrokenSource(), DemoNewsSource()]

    monkeypatch.setattr("newsroom.ingest.get_sources", broken_then_working)

    assert pick_article(plan, topic_for(plan, "ai_news"), good_model()) is not None


def test_a_post_with_no_good_enough_article_is_skipped_never_filled(plan, monkeypatch):
    def rate_everything_low(self, articles, requirements):
        return FixedRatings(1, 1, False).score_articles(articles, requirements)

    monkeypatch.setattr(DemoTextModel, "score_articles", rate_everything_low)
    save_credential(plan.user, {"kind": "text", "adapter": "demo"})
    post = Post.objects.create(
        user=plan.user, plan=plan, topic=topic_for(plan, "ai_news"), demo_mode=True
    )

    assert run_stage(post.id) == "skipped"

    post.refresh_from_db()
    assert post.article is None
    assert post.versions.count() == 0
    assert "rather than posting filler" in post.status_reason
    assert Notification.objects.filter(kind="post_skipped").count() == 1


def test_a_story_used_under_one_topic_is_not_used_again_under_another(plan, no_sources):
    story = store("ai_news", "Lab cuts 100 jobs", hours_ago=1)
    record_article_use(plan, story)
    copy = store("layoffs", "Lab cuts 100 jobs", hours_ago=1)
    copy.url_hash = story.url_hash
    copy.save()

    assert pick_article(plan, topic_for(plan, "layoffs"), good_model()) is None


def test_demo_mode_never_uses_real_articles(plan, no_sources):
    real = store("ai_news", "a real story", hours_ago=1)
    real.is_demo = False
    real.save()

    assert pick_article(plan, topic_for(plan, "ai_news"), good_model()) is None


def test_live_mode_never_uses_demo_articles(plan, no_sources, settings):
    store("ai_news", "a fictional demo story", hours_ago=1)
    settings.DEMO_MODE = False

    assert pick_article(plan, topic_for(plan, "ai_news"), good_model()) is None
