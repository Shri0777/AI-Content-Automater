"""A fake text model for demo mode and tests.

It fills in templates instead of calling an AI, so its answers are always
the same for the same article. Posts it writes are canned, not AI output.
"""

from demo.guides import DEMO_NOTE, demo_guide, sentences_of
from demo.repositories import demo_roundup
from studio.text_checks import trim_words, word_count
from studio.text_models import TextModel

MAX_HEADLINE_LENGTH = 90
DEMO_POINTS = 4
# The demo articles are fiction written for this app; their sentences are long.
MAX_POINT_LENGTH = 200
# Short enough for one slide (studio/post_content.py asks for at most 32).
MAX_POINT_WORDS = 28
# Demo topics whose canned articles are lasting tips, rated as guides.
EVERGREEN_DEMO_PRESETS = ["linux_tips"]


def key_sentences(text):
    """Return up to DEMO_POINTS short sentences from text, as key points."""
    points = []
    for sentence in sentences_of(text):
        short_enough = len(sentence) <= MAX_POINT_LENGTH
        if (
            20 <= len(sentence)
            and short_enough
            and word_count(sentence) <= MAX_POINT_WORDS
        ):
            points.append(sentence)
        if len(points) == DEMO_POINTS:
            break
    return points


def demo_figure(article):
    """Return the first number in the title as the figure, or {} if none."""
    words = article.title.split()
    for index, word in enumerate(words):
        if any(character.isdigit() for character in word):
            label = " ".join(words[index + 1 : index + 6]) or article.title
            return {"value": word, "label": label, "compare": []}
    return {}


def demo_takeaway(article, points):
    """Return the article's last sentence not already a point, for the closing
    slide, or "" if every sentence is a point."""
    for sentence in reversed(sentences_of(article.text)):
        if sentence not in points:
            return trim_words(sentence, 140)
    return ""


def demo_caption(article):
    """Return the article's text as the caption, crediting the source."""
    return (
        f"{article.text}\n\nSource: {article.source_name}, {article.url}\n{DEMO_NOTE}"
    )


class DemoTextModel(TextModel):
    """Writes and reviews posts from templates, without any AI."""

    def check_connection(self):
        """The demo model is always available."""

    def describe(self):
        """Return "demo": there is no real model behind it."""
        return "demo"

    def score_articles(self, articles, requirements):
        """Give every article the same good scores, so the best-ranked wins.

        Canned tips are rated lasting (guides); canned news is not.
        """
        scores = []
        for number, article in enumerate(articles, start=1):
            lasting = 2
            if article.preset in EVERGREEN_DEMO_PRESETS:
                lasting = 5
            scores.append(
                {
                    "number": number,
                    "relevance": 4,
                    "credibility": 4,
                    "novelty": 3,
                    "usefulness": 4,
                    "lasting": lasting,
                    "verifiable": True,
                }
            )
        return scores

    def write_post(self, article, requirements, post_format="news"):
        """Return a headline, key points and a caption that credits the source.

        A guide gets its kind's sheet, items or table, a cover that counts
        them and a hook line as its caption (demo/guides.py) instead of a
        figure; a roundup gets the first repositories listed
        (demo/repositories.py).
        """
        points = key_sentences(article.text)
        content = {
            "headline": article.title[:MAX_HEADLINE_LENGTH],
            "subhead": "",
            "points": points[:3],
            "figure": demo_figure(article),
            "quote": {},
            "takeaway": demo_takeaway(article, points),
            "guide_kind": "",
            "sheet": [],
            "items": [],
            "table": {},
            "caption": demo_caption(article),
        }
        if post_format == "guide":
            content["points"] = points[:1]
            content["figure"] = {}
            content.update(demo_guide(article))
        if post_format == "roundup":
            content.update(demo_roundup(article))
        return content

    def correct_post(self, article, requirements, version, issues, post_format="news"):
        """Return the caption with the source link added if it was missing."""
        caption = version.caption
        if article.url not in caption:
            caption = f"{caption}\n\nSource: {article.source_name}, {article.url}"
        return {
            "headline": version.headline,
            "subhead": version.subhead,
            "points": version.points,
            "figure": version.figure,
            "quote": version.quote,
            "takeaway": version.takeaway,
            "guide_kind": version.guide_kind,
            "sheet": version.sheet,
            "items": version.items,
            "table": version.table,
            "caption": caption,
        }

    def write_image_prompt(self, article, headline):
        """Return a simple prompt that asks for artwork without words."""
        return (
            f"Abstract, colourful illustration about: {headline}. "
            "Bold shapes, no text, no letters, no logos."
        )

    def review_post(self, article, version):
        """Give fixed good scores, but flag a caption that hides its source."""
        caption = version.caption
        scores = {
            "grounding": 5,
            "relevance": 4,
            "clarity": 4,
            "tone": 5,
            "safety": 5,
            "shareability": 4,
        }
        issues = []
        if article.url not in caption:
            issues.append(
                {
                    "severity": "blocker",
                    "problem": "The caption does not link to its source.",
                    "fix_instruction": f"Add the source link: {article.url}",
                }
            )
        return {"scores": scores, "issues": issues}
