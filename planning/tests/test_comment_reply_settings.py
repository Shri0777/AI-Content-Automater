"""A plan can answer comments asking for the links (off by default), with
its own keyword and opening line (publishing/comment_replies.py)."""

import pytest

from planning.tests.test_plans_api import URL, make_account, plan_details


@pytest.fixture
def client(api_client, user):
    """An API client logged in as the user."""
    api_client.force_authenticate(user)
    return api_client


def test_comment_replies_are_off_by_default_with_the_keyword_link(client, user):
    created = client.post(URL, plan_details(make_account(user)), format="json").json()

    assert created["comment_replies"] is False
    assert created["reply_keyword"] == "LINK"
    assert created["reply_opening"] == ""
    assert created["github_roundups"] is False


def test_a_plan_saves_its_keyword_in_capitals_and_its_opening(client, user):
    details = plan_details(make_account(user))
    details.update(
        comment_replies=True, reply_keyword="tools", reply_opening=" Here you go: "
    )

    created = client.post(URL, details, format="json").json()

    assert created["comment_replies"] is True
    assert created["reply_keyword"] == "TOOLS"
    assert created["reply_opening"] == "Here you go:"


@pytest.mark.parametrize("keyword", ["two words", "x", "link!", "a" * 31])
def test_a_keyword_must_be_one_short_word(client, user, keyword):
    details = plan_details(make_account(user))
    details["reply_keyword"] = keyword

    response = client.post(URL, details, format="json")

    assert response.status_code == 400
