"""Comment replies: a comment with the plan's keyword gets one private
message with the post's links, never twice, only where the platform allows
it (publishing/comment_replies.py). The demo network gives every post two
invented comments, one saying "LINK"."""

from datetime import timedelta

import pytest
from django.contrib.auth import get_user_model
from django.utils import timezone

from core.errors import ProviderError
from credentials.services import save_credential
from demo.publisher import DemoPublisher
from planning.models import ContentPlan, Topic
from publishing.comment_replies import (
    MAX_MESSAGE_LENGTH,
    asks_for_links,
    reply_text,
    reply_to_comments,
)
from publishing.models import CommentReply, Publication
from publishing.serializers import PublicationSerializer
from publishing.services import caption_for, publish_post
from social.models import SocialAccount
from studio.models import Post
from studio.runner import run_stage
from studio.statuses import change_status


@pytest.fixture
def published(db):
    """A demo roundup published to a demo account, for a plan that answers
    comments."""
    user = get_user_model().objects.create_user(
        email="ada@example.com", password="correct-horse-battery-staple"
    )
    save_credential(user, {"kind": "text", "adapter": "demo"})
    account = SocialAccount.objects.create(
        user=user, platform="demo", display_name="Demo", external_id="d1"
    )
    plan = ContentPlan.objects.create(
        user=user, name="Tools", comment_replies=True, github_roundups=True
    )
    plan.accounts.add(account)
    topic = Topic.objects.create(plan=plan, name="Linux tips", preset="linux_tips")
    post = Post.objects.create(user=user, plan=plan, topic=topic, demo_mode=True)
    for _ in ["researching", "drafting", "imaging", "reviewing"]:
        run_stage(post.id)
    post.refresh_from_db()
    change_status(post, "approved")
    publish_post(str(post.id))
    return Publication.objects.get(post=post)


@pytest.mark.parametrize(
    ("text", "asks"),
    [
        ("LINK", True),
        ("link please!", True),
        ("#Link", True),
        ("Send the link.", True),
        ("linked in", False),
        ("LINKS", False),
        ("", False),
    ],
)
def test_the_keyword_must_be_a_word_of_its_own(text, asks):
    assert asks_for_links(text, "LINK") is asks


def test_a_comment_asking_for_the_links_gets_one_private_message(published):
    assert reply_to_comments() == 1
    assert reply_to_comments() == 0

    [reply] = CommentReply.objects.all()
    assert reply.status == "sent"
    assert reply.comment_text == "LINK please! Saving this one."
    assert reply.message_id.startswith("demo-message-")
    summary = PublicationSerializer(published).data["comment_replies"]
    assert summary == {"sent": 1, "failed": 0, "error": ""}


def test_the_message_lists_each_repository_link_then_the_source(published):
    text = reply_text(published)

    opening, links, source = text.split("\n\n")
    assert opening == "Thanks for asking! Here are the links from the post:"
    assert links.splitlines()[0] == (
        "1. tidy-logs: https://example.com/demo/repos/tidy-logs"
    )
    assert len(links.splitlines()) == 4
    assert source.startswith("Source: GitHub, https://github.com/search?")


def test_the_plan_can_write_its_own_opening_and_long_lists_are_cut(published):
    plan = published.post.plan
    plan.reply_opening = "Here you go:"
    version = published.version
    version.items = version.items * 30

    text = reply_text(published)

    assert text.startswith("Here you go:\n\n1. tidy-logs")
    assert len(text) <= MAX_MESSAGE_LENGTH
    assert text.endswith(published.post.article.url)


def test_the_caption_asks_for_the_keyword_only_where_replies_work(published):
    post = published.post
    version = post.final_version()
    ask = "Comment LINK to get the links in a private message."

    assert ask in caption_for(post, version, published.account)
    post.plan.comment_replies = False
    assert ask not in caption_for(post, version, published.account)


def test_nothing_is_answered_when_the_plan_stops_answering(published):
    ContentPlan.objects.update(comment_replies=False)

    assert reply_to_comments() == 0


def test_posts_older_than_the_reply_window_are_left_alone(published):
    Publication.objects.update(published_at=timezone.now() - timedelta(days=8))

    assert reply_to_comments() == 0


def test_an_account_that_needs_relinking_sends_nothing(published):
    SocialAccount.objects.update(status="needs_reauth")

    assert reply_to_comments() == 0


def test_a_refused_message_is_recorded_and_never_sent_again(published, monkeypatch):
    def refuse(self, account, comment_id, text):
        raise ProviderError("Facebook refused the message.")

    monkeypatch.setattr(DemoPublisher, "send_private_reply", refuse)

    assert reply_to_comments() == 0
    monkeypatch.undo()
    assert reply_to_comments() == 0
    reply = CommentReply.objects.get()
    assert (reply.status, reply.error) == ("failed", "Facebook refused the message.")
    summary = PublicationSerializer(published).data["comment_replies"]
    assert summary["failed"] == 1


def test_comments_that_cannot_be_read_are_tried_again_later(published, monkeypatch):
    def unreadable(self, account, external_id):
        raise ProviderError("Facebook is down.")

    monkeypatch.setattr(DemoPublisher, "fetch_comments", unreadable)
    assert reply_to_comments() == 0
    monkeypatch.undo()

    assert reply_to_comments() == 1


def test_an_old_comment_is_not_answered(published, monkeypatch):
    old = timezone.now() - timedelta(days=8)

    def old_comments(self, account, external_id):
        return [{"id": "old", "text": "LINK", "created_at": old}]

    monkeypatch.setattr(DemoPublisher, "fetch_comments", old_comments)

    assert reply_to_comments() == 0
    assert not CommentReply.objects.exists()


def test_an_account_sends_at_most_its_daily_cap(published, monkeypatch):
    monkeypatch.setattr("publishing.comment_replies.MAX_REPLIES_A_DAY", 1)

    def many(self, account, external_id):
        now = timezone.now()
        return [{"id": f"c{n}", "text": "link", "created_at": now} for n in range(3)]

    monkeypatch.setattr(DemoPublisher, "fetch_comments", many)

    assert reply_to_comments() == 1
    assert CommentReply.objects.count() == 1
