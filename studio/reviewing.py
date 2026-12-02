"""Save the AI review of a version, with our own checks added, and decide
whether the post gets another correction round (studio/pipeline.py).
"""

from newsroom.presets import get_preset
from studio.cover_checks import cover_issues
from studio.guards import LEAK_ISSUE, leaked_instructions
from studio.models import Review
from studio.slide_checks import layout_issues
from studio.verdicts import decide_verdict

# A post is corrected at most this many times (so at most 3 versions).
MAX_CORRECTION_ROUNDS = 2


def is_strict(post):
    """Return True if the post's topic needs the stricter review rules."""
    if post.topic is None:
        return False
    return (get_preset(post.topic.preset) or {}).get("strict_review", False)


def written_text(version):
    """Return every word of a version that people will read, as one text."""
    figure = version.figure or {}
    quote = version.quote or {}
    parts = [version.headline, version.subhead, *version.points, version.caption]
    parts = parts + [version.takeaway]
    parts = parts + [figure.get("label", ""), quote.get("text", "")]
    for item in version.sheet or []:
        parts = parts + [item["term"], item["detail"]]
    return " ".join(parts + guide_words(version))


def guide_words(version):
    """Return the words of a guide's items, steps and table."""
    words = []
    for item in version.items or []:
        words = words + [item["name"], item["detail"], *item.get("checks", [])]
        for chip in item.get("chips", []):
            words = words + [chip["label"], chip["value"]]
    table = version.table or {}
    words = words + list(table.get("columns", []))
    for row in table.get("rows", []):
        words = words + list(row)
    return words


def save_review(post, version, result):
    """Save the model's review, adding our own checks' issues to it.

    A slide with too many words, or a guide cover that promises a number
    the guide does not show, is a "major" issue (a rewrite); a post that
    leaked our prompts gets a blocker.
    """
    issues = result["issues"] + layout_issues(version, post.format)
    article_text = f"{post.article.title}\n{post.article.text}"
    issues = issues + cover_issues(version, article_text)
    if leaked_instructions(written_text(version)):
        issues = issues + [LEAK_ISSUE]
    return Review.objects.create(
        version=version,
        scores=result["scores"],
        issues=issues,
        verdict=decide_verdict(result["scores"], issues, strict=is_strict(post)),
    )


def should_correct(version, review):
    """Return True if the post gets another correction round.

    Not after a pass, not after MAX_CORRECTION_ROUNDS, and not when the last
    correction did not raise the total score (it is not getting better).
    """
    if review.verdict == "pass" or version.number > MAX_CORRECTION_ROUNDS:
        return False
    if version.number == 1:
        return True
    previous = Review.objects.filter(
        version__post=version.post, version__number=version.number - 1
    ).first()
    return previous is None or review.total() > previous.total()
