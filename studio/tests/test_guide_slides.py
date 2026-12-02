"""A guide's slides: cover, reference sheet, tips and closing, matching their
reference images (see studio/tests/slide_helpers.py to update them)."""

from studio.palette import palette_for
from studio.slide_parts import Deck
from studio.slides import render_share_image, render_slides, slide_plan
from studio.tests.slide_helpers import PORTRAIT, SQUARE, as_image, matches_golden

SHEET = [
    {"term": "git restore file.txt", "detail": "Drop changes you have not staged"},
    {"term": "git restore --staged file.txt", "detail": "Unstage a file, keep it"},
    {"term": "git reset --soft HEAD~1", "detail": "Undo the last commit, keep work"},
    {"term": "git commit --amend", "detail": "Fix the last commit's message"},
    {"term": "git revert <commit>", "detail": "Undo a pushed commit with a new one"},
]


def guide_deck(theme="brand"):
    """Return a guide's deck: a reference sheet and two tips."""
    return Deck(
        headline="5 git commands that undo your mistakes",
        subhead="before anyone else notices",
        handle="@exampleguides",
        palette=palette_for("#0E1634", theme),
        source_name="Example Guides",
        kicker="Developer careers \u00b7 guide",
        points=[
            "Run git status first, so you know exactly what each command will touch.",
            "Never rewrite commits you have already pushed to a shared branch.",
        ],
        sheet=SHEET,
        takeaway="Undo locally first; revert once it is shared.",
        post_format="guide",
    )


def test_every_guide_slide_matches_its_reference_image():
    slides = render_slides(guide_deck(), *PORTRAIT)
    share = as_image(render_share_image(guide_deck(), *SQUARE))

    assert len(slides) == 5
    for number, png in enumerate(slides, start=1):
        assert matches_golden(as_image(png), f"guide_{number}"), number
    assert matches_golden(share, "guide_share_square")


def test_a_guide_is_cover_sheet_tips_and_closing():
    deck = guide_deck()
    deck.points = deck.points * 3

    assert slide_plan(deck) == [
        ("cover", 0),
        ("sheet", 1),
        ("point", 1),
        ("point", 2),
        ("closing", 0),
    ]


def test_the_paper_theme_matches_its_reference_images():
    slides = render_slides(guide_deck("paper"), *PORTRAIT)

    assert matches_golden(as_image(slides[0]), "guide_paper_cover")
    assert matches_golden(as_image(slides[1]), "guide_paper_sheet")
