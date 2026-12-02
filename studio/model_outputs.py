"""The shape a text model's JSON answer must have, checked with serializers.

A model can answer with anything, so its answer is checked exactly like
data sent to our API: with a Django REST framework serializer. An answer
that does not fit is sent back to the model once to be fixed.
"""

from rest_framework import serializers


class BarOutput(serializers.Serializer):
    """One bar of a before-and-after comparison under the figure on the cover."""

    label = serializers.CharField(max_length=60)
    # The bar's length; display is what is written on it, such as "$2.50".
    amount = serializers.FloatField(min_value=0)
    display = serializers.CharField(max_length=40)


class FigureOutput(serializers.Serializer):
    """The one number that matters most, shown big on its own slide."""

    value = serializers.CharField(max_length=40)
    label = serializers.CharField(max_length=200)
    compare = BarOutput(many=True, required=False, allow_null=True, default=None)


class QuoteOutput(serializers.Serializer):
    """A sentence copied word for word from the article, with who said it."""

    text = serializers.CharField(max_length=400)
    speaker = serializers.CharField(max_length=120, allow_blank=True)


class SheetItemOutput(serializers.Serializer):
    """One line of a guide's reference sheet: a term and what it does."""

    term = serializers.CharField(max_length=80)
    detail = serializers.CharField(max_length=200)


class ChipOutput(serializers.Serializer):
    """A small proof on a list item, such as "Stars" and "82.8k"."""

    label = serializers.CharField(max_length=30)
    value = serializers.CharField(max_length=40)


class GuideItemOutput(serializers.Serializer):
    """One slide of a "list" guide (an item) or a "steps" guide (a step)."""

    name = serializers.CharField(max_length=80)
    detail = serializers.CharField(max_length=300)
    chips = ChipOutput(many=True, required=False, default=list)
    checks = serializers.ListField(
        child=serializers.CharField(max_length=120), required=False, default=list
    )


class TableOutput(serializers.Serializer):
    """A "compare" guide's table: column headings and rows of cells."""

    columns = serializers.ListField(
        child=serializers.CharField(max_length=40, allow_blank=True),
        min_length=2,
        max_length=4,
    )
    rows = serializers.ListField(
        child=serializers.ListField(
            child=serializers.CharField(max_length=80, allow_blank=True)
        ),
        max_length=20,
    )


class DraftOutput(serializers.Serializer):
    """The answer to draft_prompt() and correct_prompt() (studio/prompts.py).

    figure, quote and takeaway may be missing or null: an article without a
    real number or a strong quote gets no figure or quote slide.
    """

    headline = serializers.CharField(max_length=200)
    # A muted second headline line on the cover; may be empty or left out.
    subhead = serializers.CharField(
        max_length=200, required=False, allow_blank=True, default=""
    )
    # One slide per point. A thin article may support only one or two.
    # A guide may have none (its items are the slides); news without any is
    # sent back by studio/slide_checks.py.
    points = serializers.ListField(
        child=serializers.CharField(max_length=300),
        allow_empty=True,
        max_length=8,
    )
    figure = FigureOutput(required=False, allow_null=True, default=None)
    quote = QuoteOutput(required=False, allow_null=True, default=None)
    takeaway = serializers.CharField(
        max_length=300, required=False, allow_blank=True, default=""
    )
    # Only guides have these; news leaves them empty or out. guide_kind
    # says which of sheet, items or table the guide is drawn from.
    guide_kind = serializers.ChoiceField(
        choices=["list", "sheet", "steps", "compare"],
        required=False,
        allow_blank=True,
        default="",
    )
    sheet = SheetItemOutput(many=True, required=False, default=list)
    items = GuideItemOutput(many=True, required=False, default=list)
    table = TableOutput(required=False, allow_null=True, default=None)
    caption = serializers.CharField(max_length=4000)


class ImagePromptOutput(serializers.Serializer):
    """The answer to IMAGE_PROMPT_PROMPT."""

    prompt = serializers.CharField(max_length=1000)


class ScoresOutput(serializers.Serializer):
    """The six review scores, each a whole number from 1 to 5."""

    grounding = serializers.IntegerField(min_value=1, max_value=5)
    relevance = serializers.IntegerField(min_value=1, max_value=5)
    clarity = serializers.IntegerField(min_value=1, max_value=5)
    tone = serializers.IntegerField(min_value=1, max_value=5)
    safety = serializers.IntegerField(min_value=1, max_value=5)
    shareability = serializers.IntegerField(min_value=1, max_value=5)


class IssueOutput(serializers.Serializer):
    """One problem the reviewer found."""

    severity = serializers.ChoiceField(choices=["minor", "blocker"])
    problem = serializers.CharField(max_length=500)
    fix_instruction = serializers.CharField(max_length=500, allow_blank=True)


class ArticleScoreOutput(serializers.Serializer):
    """The scores of one shortlisted article."""

    number = serializers.IntegerField(min_value=1)
    relevance = serializers.IntegerField(min_value=1, max_value=5)
    credibility = serializers.IntegerField(min_value=1, max_value=5)
    novelty = serializers.IntegerField(min_value=1, max_value=5)
    # Does it change something for the reader, or let them do something?
    usefulness = serializers.IntegerField(min_value=1, max_value=5)
    # Will it still be worth reading in a year (a how-to, an explainer)?
    lasting = serializers.IntegerField(min_value=1, max_value=5)
    verifiable = serializers.BooleanField()


class ArticleScoresOutput(serializers.Serializer):
    """The answer to ARTICLE_SCORES_PROMPT."""

    scores = ArticleScoreOutput(many=True)


class ReviewOutput(serializers.Serializer):
    """The answer to a review prompt (studio/prompts.py, review_prompt)."""

    scores = ScoresOutput()
    issues = IssueOutput(many=True)
