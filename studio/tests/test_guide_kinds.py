"""Each kind of guide gets its own slides: one per list item or step, a
sheet over up to 3 slides, a table over up to 2, in at most 10 slides
(reference images: see studio/tests/slide_helpers.py to update them)."""

import pytest

from studio.slides import render_share_image, render_slides, slide_plan
from studio.tests.guide_decks import LIST_ITEMS, kind_deck
from studio.tests.slide_helpers import PORTRAIT, SQUARE, as_image, matches_golden


@pytest.mark.parametrize(
    ("kind", "slide", "name"),
    [
        ("list", 2, "guide_list_item"),
        ("steps", 2, "guide_step"),
        ("compare", 2, "guide_table"),
        ("sheet", 3, "guide_sheet_page_2"),
    ],
)
def test_each_kind_matches_its_reference_image(kind, slide, name):
    slides = render_slides(kind_deck(kind), *PORTRAIT)

    assert matches_golden(as_image(slides[slide - 1]), name)


def test_the_paper_list_item_and_share_images_match_their_references():
    slides = render_slides(kind_deck("list", "paper"), *PORTRAIT)
    list_share = render_share_image(kind_deck("list"), *SQUARE)
    table_share = render_share_image(kind_deck("compare"), *SQUARE)

    assert matches_golden(as_image(slides[1]), "guide_paper_list_item")
    assert matches_golden(as_image(list_share), "guide_list_share_square")
    assert matches_golden(as_image(table_share), "guide_table_share_square")


def test_a_list_gets_one_slide_per_item_then_a_tip_and_the_closing_slide():
    assert slide_plan(kind_deck("list")) == [
        ("cover", 0),
        ("item", 1),
        ("item", 2),
        ("item", 3),
        ("point", 1),
        ("closing", 0),
    ]


def test_a_guide_never_has_more_than_ten_slides():
    deck = kind_deck("list")
    deck.items = LIST_ITEMS * 3
    deck.points = ["One tip.", "Another tip."]

    plan = slide_plan(deck)

    assert len(plan) == 10
    assert plan[-2] == ("item", 8)
    assert plan[-1] == ("closing", 0)


def test_a_long_sheet_and_a_long_table_carry_on_over_several_slides():
    sheet = kind_deck("sheet")
    sheet.sheet = sheet.sheet[:8] * 3
    table = kind_deck("compare")
    table.table = {"columns": ["Paid", "Free"], "rows": [["A", "B"]] * 12}

    assert [kind for kind, _ in slide_plan(sheet)].count("sheet") == 3
    assert ("table", 2) in slide_plan(table)


def test_steps_and_tables_render_on_every_slide_without_running_over():
    for kind in ["steps", "compare"]:
        deck = kind_deck(kind)
        assert len(render_slides(deck, *PORTRAIT)) == len(slide_plan(deck))
