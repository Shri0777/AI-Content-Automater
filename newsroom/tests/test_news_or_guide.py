"""Whether a post is news or a guide: news must be clearly useful, and when
no news is, a lasting article can make a guide instead."""

from django.utils import timezone

from newsroom.ranking import make_guide_shortlist
from newsroom.services import pick_article
from newsroom.tests.selection import (
    FixedRatings,
    RatesHowTosAsGuides,
    good_model,
    guide_model,
    store,
    topic_for,
)


def test_evergreen_tips_never_go_stale_and_become_guides(plan, no_sources):
    store("linux_tips", "An old but useful tip", hours_ago=730 * 24)

    choice = pick_article(plan, topic_for(plan, "linux_tips"), guide_model())

    assert choice.article.title == "An old but useful tip"
    assert choice.format == "guide"


def test_an_evergreen_topic_never_makes_news(plan, no_sources):
    store("linux_tips", "A tip rated as passing news only", hours_ago=1)

    assert pick_article(plan, topic_for(plan, "linux_tips"), good_model()) is None


def test_true_but_forgettable_news_is_not_enough(plan, no_sources):
    plan.evergreen_fallback = False
    store("ai_news", "Two companies sue each other", hours_ago=1)
    model = FixedRatings(5, 5, True).changed({"usefulness": 3})

    assert pick_article(plan, topic_for(plan, "ai_news"), model) is None


def test_a_repeat_is_not_news(plan, no_sources):
    plan.evergreen_fallback = False
    store("ai_news", "The same old announcement", hours_ago=1)
    model = FixedRatings(5, 5, True).changed({"novelty": 2})

    assert pick_article(plan, topic_for(plan, "ai_news"), model) is None


def test_without_good_news_a_lasting_older_article_becomes_a_guide(plan, no_sources):
    store("ai_news", "Two labs trade lawsuits", hours_ago=1)
    how_to = store("ai_news", "How to run a model on your laptop", hours_ago=20 * 24)
    model = RatesHowTosAsGuides()

    choice = pick_article(plan, topic_for(plan, "ai_news"), model)

    assert choice.article == how_to
    assert choice.format == "guide"
    assert model.calls == 2


def test_a_plan_can_turn_the_guide_fallback_off(plan, no_sources):
    plan.evergreen_fallback = False
    store("ai_news", "Two labs trade lawsuits", hours_ago=1)
    store("ai_news", "How to run a model on your laptop", hours_ago=20 * 24)

    assert pick_article(plan, topic_for(plan, "ai_news"), RatesHowTosAsGuides()) is None


def test_a_fresh_lasting_article_becomes_a_guide_without_a_second_rating(
    plan, no_sources
):
    store("ai_news", "How to read a model card", hours_ago=1)
    model = FixedRatings(5, 5, True).changed(
        {"novelty": 2, "usefulness": 5, "lasting": 5}
    )

    choice = pick_article(plan, topic_for(plan, "ai_news"), model)

    assert choice.format == "guide"
    assert model.calls == 1


def test_guides_rank_teaching_articles_first_whatever_their_age(plan, no_sources):
    store("ai_news", "Quarterly results were announced", hours_ago=2 * 24)
    how_to = store("ai_news", "How to fine-tune step by step", hours_ago=25 * 24)

    shortlist = make_guide_shortlist(plan, "ai_news", "AI", timezone.now())

    assert shortlist[0] == how_to
