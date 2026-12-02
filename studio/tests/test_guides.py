"""Guides: posts that teach something lasting, made as a reference sheet.

Background jobs run straight away in tests, so after "generate now" the post
has already gone through every stage (with the demo model and articles).
"""

from planning.models import Topic


def generate_detail(client, plan):
    """Ask for a post now and return its details from the API."""
    post_id = client.post(f"/api/v1/plans/{plan.id}/generate-now/").json()["id"]
    return client.get(f"/api/v1/posts/{post_id}/").json()


def test_an_evergreen_topic_makes_a_guide_of_its_kind(client, plan):
    plan.topics.all().delete()
    Topic.objects.create(plan=plan, name="Linux tips", preset="linux_tips")

    post = generate_detail(client, plan)

    assert post["status"] == "awaiting_approval"
    assert post["format"] == "guide"
    version = post["versions"][0]
    assert version["guide_kind"] in ["list", "steps", "compare"]
    assert len(version["items"]) >= 3 or len(version["table"]["rows"]) >= 3
    assert version["sheet"] == []
    assert version["figure"] == {}
    assert post["article"]["url"].startswith("https://example.com/demo/linux_tips/")
    assert 3 <= len(post["slide_urls"]) <= 10
    assert client.get(post["slide_urls"][1]).status_code == 200


def test_each_demo_guide_kind_is_made_and_passes_review(client, plan):
    plan.topics.all().delete()
    Topic.objects.create(plan=plan, name="Linux tips", preset="linux_tips")

    versions = {}
    for _ in range(3):
        post = generate_detail(client, plan)
        assert post["status"] == "awaiting_approval", post["status"]
        version = post["versions"][-1]
        versions[version["guide_kind"]] = version

    assert sorted(versions) == ["compare", "list", "steps"]
    assert len(versions["compare"]["table"]["rows"]) >= 3
    # One slide per item or step: cover, items, one tip, closing.
    for kind in ["list", "steps"]:
        assert versions[kind]["slide_count"] == len(versions[kind]["items"]) + 3


def test_news_posts_stay_news_and_have_no_sheet(client, plan):
    post = generate_detail(client, plan)

    assert post["format"] == "news"
    assert post["versions"][0]["sheet"] == []
    assert len(post["slide_urls"]) <= 5


def test_a_plan_shows_whether_it_falls_back_to_guides(client, plan):
    detail = client.get(f"/api/v1/plans/{plan.id}/").json()

    assert detail["evergreen_fallback"] is True


def test_a_guide_caption_repeats_its_list_and_can_end_with_keywords(client, plan):
    plan.topics.all().delete()
    Topic.objects.create(plan=plan, name="Linux tips", preset="linux_tips")
    plan.caption_keywords = True
    plan.save()

    version = generate_detail(client, plan)["versions"][-1]

    hook, listed, save, *ending = version["caption"].split("\n\n")
    assert version["review"]["verdict"] == "pass"
    assert "Demo post" in hook
    count = len(version["items"]) or len(version["table"]["rows"])
    assert len(listed.splitlines()) == count
    assert listed.startswith("1. ")
    assert save == "Save this for later."
    assert ending[-2].startswith("Source: ")
    assert ending[-1].startswith("[Linux tips, ")
    assert version["headline"].startswith(f"{count} ")
