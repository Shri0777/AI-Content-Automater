"""Roundups: a plan that asks for them gets a list of a topic's best
open-source repositories, taking turns with article guides, and never the
same repository twice (newsroom/roundups.py). Demo mode stands in for
GitHub with invented repositories (demo/repositories.py)."""

import pytest

from newsroom.models import Article, ItemUse
from newsroom.ranking import candidate_articles
from newsroom.roundups import (
    MIN_RECORDS,
    ROUNDUP_PRESET,
    choose_roundup,
    record_item_use,
    roundup_turn,
    short_count,
)
from newsroom.services import pick_article
from newsroom.tests.selection import guide_model, store, topic_for
from planning.models import Topic
from studio.models import Post


@pytest.fixture
def roundup_plan(plan):
    """The plan, making roundups."""
    plan.github_roundups = True
    plan.save()
    return plan


def test_a_roundup_is_written_from_its_records_as_one_github_article(roundup_plan):
    article, records = choose_roundup(
        roundup_plan, topic_for(roundup_plan, "llm_tools")
    )

    assert len(records) == 12
    assert article.source_name == "GitHub"
    assert article.url.startswith("https://github.com/search?q=topic%3Allm")
    assert "1. demo-org/tidy-logs" in article.text
    assert "Stars: 18,400 (18.4k)" in article.text
    assert "Licence: MIT" in article.text
    assert article.preset == ROUNDUP_PRESET


def test_a_roundup_article_is_never_offered_as_news(roundup_plan):
    article, _ = choose_roundup(roundup_plan, topic_for(roundup_plan, "llm_tools"))

    assert article not in candidate_articles(None, "llm_tools", article.published_at)
    assert Article.objects.filter(preset="llm_tools").count() == 0


def test_no_roundup_unless_the_plan_asks_and_the_topic_can_search(plan, roundup_plan):
    plan.github_roundups = False
    assert choose_roundup(plan, topic_for(plan, "llm_tools")) is None
    plan.github_roundups = True
    # Layoffs news has no GitHub search.
    assert choose_roundup(plan, topic_for(plan, "layoffs")) is None


def test_a_users_own_topic_searches_for_its_first_word(roundup_plan):
    topic = Topic.objects.create(
        plan=roundup_plan, name="Home labs", search_words="homelab, proxmox"
    )
    topic.preset = f"custom-{topic.id.hex}"
    topic.save()

    article, _ = choose_roundup(roundup_plan, topic)

    assert "q=homelab&" in article.url


def test_repositories_already_posted_are_left_out(roundup_plan):
    topic = topic_for(roundup_plan, "llm_tools")
    keys = [f"demo:{name}" for name in ["tidy-logs", "quick-serve", "note-vault"]]
    record_item_use(roundup_plan, keys)

    _, records = choose_roundup(roundup_plan, topic)

    assert records[0]["full_name"] == "demo-org/shell-buddy"
    assert len(records) == 9


def test_too_few_unused_repositories_means_no_roundup(roundup_plan):
    topic = topic_for(roundup_plan, "llm_tools")
    _, records = choose_roundup(roundup_plan, topic)
    left = MIN_RECORDS - 1
    record_item_use(roundup_plan, [record["key"] for record in records[left:]])

    assert choose_roundup(roundup_plan, topic) is None
    assert ItemUse.objects.filter(plan=roundup_plan).count() == 12 - left


def test_roundups_and_article_guides_take_turns(roundup_plan, no_sources):
    topic = topic_for(roundup_plan, "linux_tips")
    store("linux_tips", "A useful old tip", hours_ago=24)
    assert roundup_turn(roundup_plan)

    first = pick_article(roundup_plan, topic, guide_model())
    Post.objects.create(user=roundup_plan.user, plan=roundup_plan, format=first.format)
    second = pick_article(roundup_plan, topic, guide_model())

    assert (first.format, second.format) == ("roundup", "guide")
    assert len(first.records) == 12
    assert second.article.title == "A useful old tip"


def test_without_a_good_article_a_roundup_is_made_anyway(roundup_plan, no_sources):
    Post.objects.create(user=roundup_plan.user, plan=roundup_plan, format="roundup")

    choice = pick_article(
        roundup_plan, topic_for(roundup_plan, "linux_tips"), guide_model()
    )

    assert choice.format == "roundup"


def test_a_plan_without_roundups_never_takes_a_turn(plan):
    assert not roundup_turn(plan)


@pytest.mark.parametrize(
    ("number", "written"),
    [
        (950, "950"),
        (1000, "1k"),
        (12_450, "12.4k"),
        (165_000, "165k"),
        (1_250_000, "1.2M"),
    ],
)
def test_star_counts_are_written_as_people_write_them(number, written):
    assert short_count(number) == written
