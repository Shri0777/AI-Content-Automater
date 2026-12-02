"""Repositories from GitHub's keyless search: only ones worth recommending,
asked politely (a cached search and a daily cap) (newsroom/github.py)."""

import pytest

from core.errors import ProviderError
from newsroom.budgets import requests_used_today
from newsroom.github import repository_record, search_page, search_repositories
from newsroom.roundups import found_records

GOOD = {
    "full_name": "Ollama/ollama",
    "name": "ollama",
    "html_url": "https://github.com/ollama/ollama",
    "description": "Get up and running with  large language models.",
    "stargazers_count": 165000,
    "license": {"spdx_id": "MIT"},
    "language": "Go",
    "pushed_at": "2026-11-30T10:00:00Z",
    "archived": False,
    "fork": False,
}


@pytest.fixture
def github(db, stub_server, settings):
    """A stub GitHub search that answers with one good and one archived repo."""
    settings.DEMO_MODE = False
    settings.GITHUB_SEARCH_URL = f"{stub_server.base_url}/search/repositories"
    items = [GOOD, {**GOOD, "full_name": "old/tool", "archived": True}]
    answer = {"json": {"total_count": 2, "items": items}}
    stub_server.set_route("GET", "/search/repositories", answer)
    return stub_server


def test_a_maintained_licensed_repository_becomes_a_record():
    record = repository_record(GOOD)

    assert record["key"] == "github:ollama/ollama"
    assert record["description"] == "Get up and running with large language models."
    assert (record["stars"], record["licence"], record["language"]) == (
        165000,
        "MIT",
        "Go",
    )


@pytest.mark.parametrize(
    "change",
    [
        {"archived": True},
        {"fork": True},
        {"license": None},
        {"license": {"spdx_id": "NOASSERTION"}},
        {"language": None},
        {"description": ""},
        {"stargazers_count": 50},
        {"pushed_at": None},
    ],
)
def test_repositories_not_worth_recommending_are_left_out(change):
    assert repository_record({**GOOD, **change}) is None


def test_a_search_asks_for_popular_maintained_repositories_once(github):
    first = search_repositories("topic:llm")
    again = search_repositories("topic:llm")

    assert [record["full_name"] for record in first] == ["Ollama/ollama"]
    assert again == first
    [request] = github.requests_to("/search/repositories")
    assert request["query"]["q"].startswith("topic:llm stars:>=200 archived:false")
    assert request["query"]["sort"] == "stars"
    assert request["headers"]["X-GitHub-Api-Version"] == "2022-11-28"
    assert requests_used_today("github") == 1


def test_a_rate_limited_search_means_no_roundup_rather_than_a_crash(github):
    github.set_route("GET", "/search/repositories", {"status": 429, "json": {}})

    with pytest.raises(ProviderError):
        search_repositories("topic:cli")
    assert found_records("topic:cli") == []


def test_the_search_page_shows_people_the_same_search():
    assert search_page("topic:llm") == (
        "https://github.com/search?q=topic%3Allm&type=repositories&s=stars&o=desc"
    )
