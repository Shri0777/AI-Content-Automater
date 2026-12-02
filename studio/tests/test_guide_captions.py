"""A guide's caption is built in plain code: the model's hook and hashtags,
the checked items as a numbered list, a save line and the source
(studio/guide_captions.py)."""

from types import SimpleNamespace

from studio.guide_captions import (
    MAX_CAPTION_LENGTH,
    caption_keywords,
    guide_caption,
    post_caption,
)

ARTICLE = SimpleNamespace(source_name="Example Guides", url="https://example.com/a")
LIST_GUIDE = {
    "headline": "3 free screen recorders",
    "caption": "Stop paying for screen recording. #obs #linux #free #video",
    "guide_kind": "list",
    "items": [
        {"name": "OBS Studio", "detail": "Records and streams.", "chips": []},
        {"name": "ShareX", "detail": "Captures screenshots.", "chips": []},
        {"name": "Kooha,", "detail": "Records Linux desktops.", "chips": []},
    ],
}


def test_a_list_caption_has_the_hook_list_save_line_hashtags_and_source():
    caption = guide_caption(LIST_GUIDE, ARTICLE)

    assert caption == (
        "Stop paying for screen recording.\n\n"
        "1. OBS Studio: Records and streams.\n"
        "2. ShareX: Captures screenshots.\n"
        "3. Kooha: Records Linux desktops.\n\n"
        "Save this for later.\n\n"
        "#obs #linux #free\n\n"
        "Source: Example Guides, https://example.com/a"
    )


def test_building_a_finished_caption_again_changes_nothing():
    first = guide_caption(LIST_GUIDE, ARTICLE, ["Creator tools"])
    again = guide_caption({**LIST_GUIDE, "caption": first}, ARTICLE, ["Creator tools"])

    assert again == first


def test_a_table_row_names_its_columns_and_skips_blank_cells():
    compare = {
        "caption": "Paid apps have free twins.",
        "guide_kind": "compare",
        "table": {
            "columns": ["Paid", "Price", "Free"],
            "rows": [["Photoshop", "$22.99 a month", "GIMP"], ["ShareX", "", ""]],
        },
    }

    listed = guide_caption(compare, ARTICLE).split("\n\n")[1]

    assert listed == "1. Photoshop: Price: $22.99 a month; Free: GIMP\n2. ShareX"


def test_a_caption_too_long_for_instagram_keeps_only_the_names():
    sheet = []
    for number in range(24):
        sheet.append({"term": f"setting_{number}", "detail": "word " * 30})
    long_sheet = {"caption": "Settings.", "guide_kind": "sheet", "sheet": sheet}

    caption = guide_caption(long_sheet, ARTICLE)

    assert len(caption) <= MAX_CAPTION_LENGTH
    assert "\n24. setting_23\n" in caption


def test_a_missing_hook_falls_back_to_the_headline():
    caption = guide_caption({**LIST_GUIDE, "caption": "#obs"}, ARTICLE)

    assert caption.startswith("3 free screen recorders\n\n1. OBS Studio")


def test_keywords_are_the_topic_then_the_names_without_repeats():
    keywords = caption_keywords(
        "Creator tools", {**LIST_GUIDE, "items": LIST_GUIDE["items"] * 4}
    )

    assert keywords == ["Creator tools", "OBS Studio", "ShareX", "Kooha"]


def test_news_keeps_the_models_caption_and_a_plan_can_add_keywords():
    plan = SimpleNamespace(caption_keywords=True)
    topic = SimpleNamespace(name="Creator tools")
    news = SimpleNamespace(format="news", plan=plan, topic=topic, article=ARTICLE)
    guide = SimpleNamespace(format="guide", plan=plan, topic=topic, article=ARTICLE)

    assert post_caption(news, LIST_GUIDE) == LIST_GUIDE["caption"]
    assert post_caption(guide, LIST_GUIDE).endswith(
        "\n\n[Creator tools, OBS Studio, ShareX, Kooha]"
    )
