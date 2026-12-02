"""Roundups end to end, and each item checked against its own record
(studio/roundup_items.py). Background jobs run straight away in tests, so
after "generate now" the post has gone through every stage with the demo
model and the demo repositories."""

from newsroom.models import ItemUse
from planning.models import Topic
from studio.models import Post
from studio.post_items import PostItem
from studio.roundup_items import checked_roundup, matching_record
from studio.tests.test_guides import generate_detail


def roundup_plan(plan):
    """Make plan follow Linux tips and make roundups."""
    plan.topics.all().delete()
    Topic.objects.create(plan=plan, name="Linux tips", preset="linux_tips")
    plan.github_roundups = True
    plan.save()
    return plan


def records_of(post):
    """Return the post's saved records."""
    return list(PostItem.objects.filter(post_id=post["id"]))


def test_a_roundup_is_made_from_repositories_and_passes_review(client, plan):
    post = generate_detail(client, roundup_plan(plan))

    assert post["status"] == "awaiting_approval"
    assert post["format"] == "roundup"
    version = post["versions"][-1]
    assert version["guide_kind"] == "list"
    assert version["headline"].startswith("4 picks: ")
    assert [item["name"] for item in version["items"]] == [
        "tidy-logs",
        "quick-serve",
        "note-vault",
        "shell-buddy",
    ]
    assert version["items"][0]["chips"] == [
        {"label": "Stars", "value": "18.4k"},
        {"label": "Licence", "value": "MIT"},
        {"label": "Language", "value": "Go"},
    ]
    assert version["review"]["verdict"] == "pass"
    assert post["article"]["source_name"] == "GitHub"
    assert len(records_of(post)) == 12
    assert version["slide_count"] == 4 + 2


def test_a_roundup_caption_links_every_repository(client, plan):
    version = generate_detail(client, roundup_plan(plan))["versions"][-1]

    listed = version["caption"].split("\n\n")[1].splitlines()
    assert listed[0] == (
        "1. tidy-logs: Folds noisy log files into short, readable summaries. "
        "(example.com/demo/repos/tidy-logs)"
    )
    assert len(listed) == 4


def test_the_next_roundup_has_new_repositories(client, plan):
    roundup_plan(plan)
    first = generate_detail(client, plan)
    Post.objects.filter(id=first["id"]).update(format="guide")

    second = generate_detail(client, plan)

    assert second["format"] == "roundup"
    names = [item["name"] for item in second["versions"][-1]["items"]]
    assert names[0] == "pixel-trim"
    assert ItemUse.objects.filter(plan=plan).count() == 8


def test_an_item_must_name_one_record_and_use_only_its_numbers(client, plan):
    post = Post.objects.get(id=generate_detail(client, roundup_plan(plan))["id"])
    written = {
        "items": [
            {"name": "demo-org/tidy-logs", "detail": "Loved by 18,400 people."},
            {"name": "quick-serve", "detail": "Trusted by 18,400 people."},
            {"name": "Tidy-Logs", "detail": "Said twice."},
            {"name": "not-listed", "detail": "Made up."},
            {"name": "note-vault", "detail": "Keeps encrypted notes."},
            {"name": "shell-buddy", "detail": "Pick 1 of its modes."},
        ],
        "guide_kind": "sheet",
    }

    checked = checked_roundup(post, written)

    assert checked["guide_kind"] == "list"
    assert [item["name"] for item in checked["items"]] == ["tidy-logs", "note-vault"]
    assert checked["items"][1]["link"] == "https://example.com/demo/repos/note-vault"


def test_a_short_name_shared_by_two_records_means_neither():
    first = PostItem(full_name="alpha/kit", name="kit")
    second = PostItem(full_name="beta/kit", name="kit")

    assert matching_record("kit", [first, second]) is None
    assert matching_record("beta/kit", [first, second]) is second


def test_a_plan_shows_whether_it_makes_roundups(client, plan):
    detail = client.get(f"/api/v1/plans/{plan.id}/").json()

    assert detail["github_roundups"] is False
