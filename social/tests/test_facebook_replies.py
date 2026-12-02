"""Facebook Pages answering a comment with one private message, in the shape
Meta's docs give (social/facebook_publisher.py)."""

from social.models import SocialAccount
from social.platforms import get_publisher
from social.tests.linking import link_with_oauth, start_link
from tests.social_stubs import add_facebook_routes, facebook_page

COMMENTS_PATH = "/facebook/page-1_9876543210/comments"
MESSAGES_PATH = "/facebook/page-1/messages"


def linked_page(client, platforms):
    """Link one Page through Facebook Login and return its account."""
    add_facebook_routes(platforms, [facebook_page("page-1", ["CREATE_CONTENT"])])
    link_with_oauth(client, "facebook")
    return SocialAccount.objects.get()


def test_linking_asks_for_leave_to_send_messages(client, platforms):
    approval = start_link(client, "facebook")

    assert "pages_messaging" in approval["scope"]


def test_a_page_linked_before_comment_replies_must_be_linked_again(client, platforms):
    account = linked_page(client, platforms)
    publisher = get_publisher("facebook")
    assert publisher.can_reply_privately(account)

    account.scopes = "pages_show_list,pages_manage_posts,pages_read_engagement"

    assert not publisher.can_reply_privately(account)


def test_comments_are_read_from_every_level_with_their_times(client, platforms):
    account = linked_page(client, platforms)
    comments = [
        {"id": "c1", "message": "LINK", "created_time": "2026-12-02T10:00:00+0000"},
        {"id": "c2", "created_time": "2026-12-02T11:00:00+0000"},
    ]
    platforms.set_route("GET", COMMENTS_PATH, {"json": {"data": comments}})

    found = get_publisher("facebook").fetch_comments(account, "page-1_9876543210")

    assert [comment["id"] for comment in found] == ["c1", "c2"]
    assert found[0]["text"] == "LINK"
    assert found[1]["text"] == ""
    assert found[0]["created_at"].isoformat() == "2026-12-02T10:00:00+00:00"
    request = platforms.requests_to(COMMENTS_PATH)[0]
    assert request["query"]["filter"] == "stream"
    assert request["query"]["fields"] == "id,message,created_time"
    assert request["query"]["access_token"] == "page-token-page-1"


def test_a_private_reply_names_the_comment_and_sends_text(client, platforms):
    account = linked_page(client, platforms)
    answer = {"recipient_id": "person-1", "message_id": "m-1"}
    platforms.set_route("POST", MESSAGES_PATH, {"json": answer})

    message_id = get_publisher("facebook").send_private_reply(
        account, "c1", "Here are the links."
    )

    assert message_id == "m-1"
    request = platforms.requests_to(MESSAGES_PATH)[0]
    assert request["body"] == {
        "recipient": {"comment_id": "c1"},
        "message": {"text": "Here are the links."},
    }
    assert request["query"]["access_token"] == "page-token-page-1"
