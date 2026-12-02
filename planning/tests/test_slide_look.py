"""How a plan's posts look: the theme and the handle shown on every slide,
and whether guide captions end with a keyword list."""

import pytest

from planning.tests.test_plans_api import URL, make_account, plan_details


@pytest.fixture
def client(api_client, user):
    """An API client logged in as the user."""
    api_client.force_authenticate(user)
    return api_client


def test_a_plan_uses_the_brand_theme_and_no_handle_by_default(client, user):
    created = client.post(URL, plan_details(make_account(user)), format="json")

    assert created.json()["slide_theme"] == "brand"
    assert created.json()["display_handle"] == ""
    assert created.json()["caption_keywords"] is False


def test_a_handle_is_saved_with_an_at_sign(client, user):
    details = plan_details(make_account(user))
    details.update({"display_handle": "your.brand_1", "slide_theme": "paper"})
    details["caption_keywords"] = True

    created = client.post(URL, details, format="json").json()

    assert created["display_handle"] == "@your.brand_1"
    assert created["slide_theme"] == "paper"
    assert created["caption_keywords"] is True


@pytest.mark.parametrize("handle", ["two words", "@" + "a" * 31, "emoji😀"])
def test_a_handle_must_look_like_an_instagram_name(client, user, handle):
    details = plan_details(make_account(user))
    details["display_handle"] = handle

    assert client.post(URL, details, format="json").status_code == 400
