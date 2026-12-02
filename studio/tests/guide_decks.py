"""Example decks of each guide kind for the slide tests (the words are made
up for the tests; nothing is checked against an article here)."""

from studio.palette import palette_for
from studio.slide_parts import Deck

LIST_ITEMS = [
    {
        "name": "OBS Studio",
        "detail": "Records your screen and webcam, and streams them live.",
        "chips": [
            {"label": "Price", "value": "$0"},
            {"label": "Stars", "value": "62.1k"},
            {"label": "Runs on", "value": "Linux, macOS, Windows"},
        ],
        "checks": [],
    },
    {
        "name": "ShareX",
        "detail": "Captures screenshots and short clips with one shortcut.",
        "chips": [{"label": "Price", "value": "$0"}],
        "checks": [],
    },
    {
        "name": "Kooha",
        "detail": "A simple recorder for Linux desktops that just works.",
        "chips": [],
        "checks": [],
    },
]

STEPS = [
    {
        "name": "Write down what the page must do",
        "detail": "List the one action a visitor should take, and cut every "
        "link and button that does not lead to it.",
        "chips": [],
        "checks": ["One headline", "One button", "No menu"],
    },
    {
        "name": "Show proof near the button",
        "detail": "Put a short customer quote or a number next to the button.",
        "chips": [],
        "checks": [],
    },
    {
        "name": "Test it on a phone",
        "detail": "Open the page on a phone and time how long the button takes "
        "to appear.",
        "chips": [],
        "checks": ["Under 3 seconds"],
    },
]

TABLE = {
    "columns": ["Paid", "Price", "Free instead"],
    "rows": [
        ["Photoshop", "$22.99 a month", "GIMP"],
        ["Final Cut Pro", "$299.99", "Kdenlive"],
        ["Microsoft 365", "$9.99 a month", "LibreOffice"],
        ["Notion Plus", "$10 a month", "Obsidian"],
    ],
}

SHEET_LINES = []
for number in range(1, 12):
    SHEET_LINES.append(
        {"term": f"setting.number_{number}", "detail": f"What setting {number} does"}
    )


def kind_deck(kind, theme="brand"):
    """Return a guide deck of kind, with one tip."""
    deck = Deck(
        headline="3 free screen recorders that replace paid apps",
        handle="@exampleguides",
        palette=palette_for("#0E1634", theme),
        source_name="Example Guides",
        kicker="Creator tools · guide",
        points=["Record a short test clip first and check the sound before you go."],
        takeaway="Pick one and record a 30-second test today.",
        post_format="guide",
        guide_kind=kind,
    )
    if kind == "list":
        deck.items = LIST_ITEMS
    elif kind == "steps":
        deck.headline = "3 steps to a landing page that converts"
        deck.items = STEPS
    elif kind == "compare":
        deck.headline = "4 paid apps and the free ones to use instead"
        deck.table = TABLE
    else:
        deck.headline = "11 settings worth changing on day one"
        deck.sheet = SHEET_LINES
    return deck
