"""A guide's cover must count what the guide shows, and may only say "free"
when the article does (studio/cover_checks.py)."""

from types import SimpleNamespace

from studio.cover_checks import cover_counts, cover_issues

ARTICLE = "OBS Studio is free. ShareX captures screenshots. Kooha records Linux."
PAID_ARTICLE = "Photoshop costs $22.99 a month. Final Cut Pro costs $299.99."
ITEM = {"name": "OBS Studio", "detail": "Records.", "chips": [], "checks": []}


def guide(headline, kind="list", count=3, subhead=""):
    """Return a guide version of kind showing count items, rows or lines."""
    version = SimpleNamespace(
        headline=headline,
        subhead=subhead,
        guide_kind=kind,
        items=[],
        sheet=[],
        table={},
    )
    if kind == "sheet":
        version.sheet = [{"term": "ls", "detail": "Lists files"}] * count
    elif kind == "compare":
        version.table = {"columns": ["Paid", "Free"], "rows": [["A", "B"]] * count}
    else:
        version.items = [ITEM] * count
    return version


def problems(version, article=ARTICLE):
    """Return the problems of the version's cover."""
    return [issue["problem"] for issue in cover_issues(version, article)]


def test_a_cover_that_counts_what_the_guide_shows_passes():
    assert problems(guide("3 screen recorders worth installing")) == []
    assert problems(guide("Three screen recorders worth installing")) == []
    assert problems(guide("8 settings to change", kind="sheet", count=8)) == []


def test_a_cover_promising_more_than_the_checks_left_is_sent_back():
    found = cover_issues(guide("5 screen recorders worth installing"), ARTICLE)

    assert found[0]["severity"] == "major"
    assert found[0]["problem"].startswith("The cover promises 5 but the guide shows 3")
    assert "Change the number on the cover to 3" in found[0]["fix_instruction"]


def test_a_list_cover_needs_a_number_but_a_compare_cover_may_name_a_contrast():
    assert "has no number" in problems(guide("Screen recorders worth installing"))[0]
    assert problems(guide("Paid apps vs their free twins", kind="compare")) == []
    compare = guide("5 paid apps and free twins", kind="compare", count=4)
    assert "promises 5 but the guide shows 4 table rows" in problems(compare)[0]


def test_prices_shares_and_years_are_not_counts():
    assert cover_counts("Save $300 with 3 tools in 2027") == [3]
    assert cover_counts("50% faster builds with GPT4") == []
    assert cover_counts("2.5 hours, 4 steps, done.") == [4]
    assert cover_counts("120 shortcuts worth learning") == [120]


def test_counts_written_as_words_are_read():
    assert cover_counts("Twenty-five shortcuts and thirty tips") == [25, 30]
    assert cover_counts("A dozen tools, half a dozen of them free") == [12, 6]
    assert cover_counts("Two ways to undo, all in one place") == [2]
    assert cover_counts("Twenty one commands") == [21]
    assert problems(guide("A dozen settings", kind="sheet", count=12)) == []


def test_free_is_only_allowed_when_the_article_says_so():
    free = guide("3 free tools that replace paid apps")
    subhead_free = guide("3 tools that replace paid apps", subhead="all of them free")

    assert problems(free) == []
    assert "does not say it is free" in problems(free, PAID_ARTICLE)[0]
    assert "does not say it is free" in problems(subhead_free, PAID_ARTICLE)[0]
    assert problems(guide("3 hands-free tools for paid apps"), PAID_ARTICLE) == []
    assert problems(free, "It costs $0 to start. " + PAID_ARTICLE) == []


def test_news_covers_are_not_checked_here():
    news = guide("Free lunch for 5 people", kind="")

    assert cover_issues(news, PAID_ARTICLE) == []
