"""A guide's content is checked against its article in plain code: names,
terms, chip values and table cells must be the article's own, and a guide
with too little left, or too many words on a slide, is sent back."""

import json
from types import SimpleNamespace

from studio.guide_content import guide_fields
from studio.post_content import finished_post
from studio.slide_checks import layout_issues
from studio.text_models import TextModel

ARTICLE_TEXT = (
    "OBS Studio is free and has 62.1k stars on GitHub. ShareX captures "
    "screenshots. Kooha records Linux desktops. Photoshop costs $22.99 a "
    "month; GIMP is free. Final Cut Pro costs $299.99, while Kdenlive costs "
    "nothing. Step one takes 10 minutes."
)
ARTICLE = SimpleNamespace(
    url="https://example.com/tools",
    source_name="Example Guides",
    title="Free screen recorders",
    text=ARTICLE_TEXT,
)


def item(name, chips=(), checks=(), detail="What it does."):
    """Return one item as a text model would write it."""
    return {
        "name": name,
        "detail": detail,
        "chips": list(chips),
        "checks": list(checks),
    }


def test_a_list_keeps_only_items_and_chips_the_article_backs():
    fields = guide_fields(
        {
            "guide_kind": "list",
            "items": [
                item(
                    "OBS Studio",
                    chips=[
                        {"label": "Stars", "value": "62.1k"},
                        {"label": "Price", "value": "free"},
                        {"label": "Users", "value": "5 million"},
                    ],
                ),
                item("Loom"),
                item("Kooha"),
            ],
        },
        ARTICLE_TEXT,
    )

    names = [kept["name"] for kept in fields["items"]]
    assert names == ["OBS Studio", "Kooha"]
    chips = fields["items"][0]["chips"]
    assert chips == [
        {"label": "Stars", "value": "62.1k"},
        {"label": "Price", "value": "free"},
    ]


def test_a_step_with_a_number_the_article_does_not_give_is_dropped():
    fields = guide_fields(
        {
            "guide_kind": "steps",
            "items": [
                item("Set it up", detail="It takes 10 minutes.", checks=["Done"]),
                item("Record", detail="Record for 45 minutes."),
            ],
        },
        ARTICLE_TEXT,
    )

    assert [kept["name"] for kept in fields["items"]] == ["Set it up"]
    assert fields["items"][0]["checks"] == ["Done"]


def test_a_table_keeps_only_rows_copied_from_the_article():
    fields = guide_fields(
        {
            "guide_kind": "compare",
            "table": {
                "columns": ["Paid", "Price", "Free"],
                "rows": [
                    ["Photoshop", "$22.99 a month", "GIMP"],
                    ["Final Cut Pro", "$299.99", "Kdenlive"],
                    ["Premiere Pro", "$22.99 a month", "Kdenlive"],
                    ["ShareX", "-"],
                    ["", "$299.99", "GIMP"],
                ],
            },
        },
        ARTICLE_TEXT,
    )

    assert fields["table"]["rows"] == [
        ["Photoshop", "$22.99 a month", "GIMP"],
        ["Final Cut Pro", "$299.99", "Kdenlive"],
        ["ShareX", "-", ""],
    ]


def test_only_the_chosen_kind_keeps_its_content_and_no_kind_means_a_sheet():
    answer = {
        "guide_kind": "list",
        "items": [item("Kooha")],
        "sheet": [{"term": "ShareX", "detail": "Screenshots"}],
        "table": {"columns": ["A", "B"], "rows": [["GIMP", "free"]]},
    }

    listed = guide_fields(answer, ARTICLE_TEXT)
    answer["guide_kind"] = ""
    sheet = guide_fields(answer, ARTICLE_TEXT)

    assert (listed["sheet"], listed["table"]) == ([], {})
    assert sheet["guide_kind"] == "sheet"
    assert sheet["sheet"] == [{"term": "ShareX", "detail": "Screenshots"}]
    assert sheet["items"] == []


def test_news_has_none_of_a_guides_parts():
    answer = {
        "headline": "OBS Studio passes 62.1k stars",
        "points": ["OBS Studio is free."],
        "caption": "OBS Studio.",
        "guide_kind": "list",
        "items": [item("Kooha")],
    }

    content = finished_post(answer, ARTICLE, "news")

    assert content["guide_kind"] == ""
    assert (content["items"], content["table"], content["sheet"]) == ([], {}, [])


def version_of(kind, items=(), table=None):
    """Return a guide version of kind with the given items or table."""
    return SimpleNamespace(
        headline="3 free screen recorders",
        subhead="",
        points=[],
        figure={},
        takeaway="",
        guide_kind=kind,
        sheet=[],
        items=list(items),
        table=table or {},
    )


def test_a_thin_guide_of_any_kind_is_sent_back():
    thin_list = version_of("list", items=[item("Kooha")])
    thin_table = version_of("compare", table={"columns": ["A", "B"], "rows": []})

    list_issues = layout_issues(thin_list, "guide")
    table_issues = layout_issues(thin_table, "guide")

    assert "1 items" in list_issues[0]["problem"]
    assert "0 table rows" in table_issues[0]["problem"]


def test_a_wordy_step_or_check_is_sent_back_and_a_tidy_one_is_not():
    tidy = [item("Write it down", checks=["One button"])] * 3
    wordy = tidy[:2] + [item("Test", detail="word " * 40, checks=["word " * 12])]

    assert layout_issues(version_of("steps", items=tidy), "guide") == []
    problems = [
        issue["problem"]
        for issue in layout_issues(version_of("steps", items=wordy), "guide")
    ]

    assert problems == [
        "The detail of item 3 is too long for its slide.",
        "A check on step 3 is too long to scan.",
    ]


def test_news_without_key_points_is_sent_back():
    version = version_of("")

    issues = layout_issues(version, "news")

    assert "no key points" in issues[0]["problem"]


class AnswersWithAList(TextModel):
    """A text model that answers every request with one list guide."""

    def ask(self, system, messages):
        """Return a list guide as JSON, as a real model would."""
        self.system = system
        return json.dumps(
            {
                "headline": "3 free screen recorders",
                "guide_kind": "list",
                "items": [item("OBS Studio"), item("ShareX"), item("Kooha")],
                "points": [],
                "caption": "Three free recorders.",
            }
        )


def test_a_models_list_guide_is_read_checked_and_kept():
    model = AnswersWithAList(SimpleNamespace(adapter="test", model_name="t"), "key")

    content = model.write_post(ARTICLE, "", "guide")

    assert '"guide_kind"' in model.system
    assert content["guide_kind"] == "list"
    assert len(content["items"]) == 3
    assert content["points"] == []


class RecordsTheReview(TextModel):
    """A text model that gives a clean review and keeps the prompt it got."""

    def ask(self, system, messages):
        """Return six good scores and no issues, as JSON."""
        self.system = system
        names = ["grounding", "relevance", "clarity", "tone", "safety"]
        scores = dict.fromkeys(names + ["shareability"], 5)
        return json.dumps({"scores": scores, "issues": []})


def test_a_guide_is_reviewed_on_whether_someone_would_save_it():
    model = RecordsTheReview(SimpleNamespace(adapter="test", model_name="t"), "key")
    guide = version_of("list", items=[item("Kooha")])
    news = version_of("")
    for version in [guide, news]:
        version.caption = "Three free recorders."
        version.quote = {}
    guide.post = SimpleNamespace(format="guide")

    model.review_post(ARTICLE, guide)
    guide_system = model.system
    model.review_post(ARTICLE, news)

    assert "someone would save this to use again" in guide_system
    assert "send this to a colleague" in model.system
