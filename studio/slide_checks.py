"""Find slides that hold too many words, in plain code, for free.

Each problem becomes a "major" issue, which sends the post back for a
rewrite (studio/verdicts.py). The limits follow post_creation.md: a news slide
is read in about two seconds, and a guide needs enough items, steps, rows or
sheet lines to be worth saving.
"""

from studio.models import GUIDE_FORMATS
from studio.text_checks import word_count

# The prompts ask for fewer words; these leave a little room before a
# rewrite is demanded.
HEADLINE_WORD_LIMIT = 14
SUBHEAD_WORD_LIMIT = 10
POINT_WORD_LIMIT = 32
TAKEAWAY_WORD_LIMIT = 25
DETAIL_WORD_LIMIT = 14
FIGURE_VALUE_LIMIT = 14
MIN_SHEET_ITEMS = 3
# A list item's detail, a step's name, how and checks.
ITEM_DETAIL_WORD_LIMIT = 18
STEP_NAME_WORD_LIMIT = 10
STEP_DETAIL_WORD_LIMIT = 36
CHECK_WORD_LIMIT = 10
# Fewer than this many items, steps or table rows is not worth saving.
MIN_GUIDE_ITEMS = 3
# What a guide of each kind is made of, for the "too thin" issue.
KIND_PARTS = {"list": "items", "steps": "steps", "compare": "table rows"}


def major_issue(problem, fix_instruction):
    """Return one issue that sends the post back for a rewrite."""
    return {
        "severity": "major",
        "problem": problem,
        "fix_instruction": fix_instruction,
    }


def layout_issues(version, post_format="news"):
    """Return a major issue for each slide that holds too many words, and
    for a guide whose reference sheet is too thin."""
    issues = headline_issues(version)
    for number, point in enumerate(version.points, start=1):
        if word_count(point) > POINT_WORD_LIMIT:
            issues.append(
                major_issue(
                    f"Key point {number} has {word_count(point)} words; its "
                    "slide becomes a wall of text.",
                    f"Rewrite key point {number} in 15 to 25 words.",
                )
            )
    issues = issues + figure_and_takeaway_issues(version)
    if post_format in GUIDE_FORMATS:
        return issues + guide_issues(version)
    if not version.points:
        issues.append(
            major_issue(
                "The post has no key points, so it has no slides between the "
                "cover and the closing slide.",
                "Write 2 to 4 key points, each 15 to 25 words.",
            )
        )
    return issues


def guide_issues(version):
    """Return major issues for a guide's own layout (guide_kind)."""
    kind = version.guide_kind or "sheet"
    if kind == "sheet":
        return sheet_issues(version)
    if kind == "compare":
        count = len((version.table or {}).get("rows", []))
        return thin_guide_issues(kind, count)
    issues = thin_guide_issues(kind, len(version.items or []))
    for number, item in enumerate(version.items or [], start=1):
        issues = issues + item_issues(kind, number, item)
    return issues


def thin_guide_issues(kind, count):
    """Return a major issue if a guide has fewer than MIN_GUIDE_ITEMS parts."""
    if count >= MIN_GUIDE_ITEMS:
        return []
    parts = KIND_PARTS[kind]
    return [
        major_issue(
            f"The guide has {count} {parts} backed by the article; it needs at "
            f"least {MIN_GUIDE_ITEMS}.",
            f"Give 3 to 8 {parts}, each copied from or stated in the article, "
            "or choose the guide kind that suits the article better.",
        )
    ]


def item_issues(kind, number, item):
    """Return major issues for a list item or step too wordy for its slide."""
    if kind == "list":
        limits = [("detail", ITEM_DETAIL_WORD_LIMIT, 14)]
    else:
        limits = [
            ("name", STEP_NAME_WORD_LIMIT, 8),
            ("detail", STEP_DETAIL_WORD_LIMIT, 30),
        ]
    issues = []
    for key, limit, asked in limits:
        if word_count(item[key]) > limit:
            issues.append(
                major_issue(
                    f"The {key} of item {number} is too long for its slide.",
                    f"Rewrite the {key} of item {number} in at most {asked} words.",
                )
            )
    for check in item.get("checks", []):
        if word_count(check) > CHECK_WORD_LIMIT:
            issues.append(
                major_issue(
                    f"A check on step {number} is too long to scan.",
                    f"Rewrite each check on step {number} in at most 8 words.",
                )
            )
    return issues


def headline_issues(version):
    """Return major issues for a headline or subhead too long for the cover."""
    issues = []
    if word_count(version.headline) > HEADLINE_WORD_LIMIT:
        issues.append(
            major_issue(
                "The headline is too long to read at a glance on the cover.",
                "Rewrite the headline in at most 12 words, keeping who acted "
                "and the number or the people affected.",
            )
        )
    if word_count(getattr(version, "subhead", "")) > SUBHEAD_WORD_LIMIT:
        issues.append(
            major_issue(
                "The subhead is too long for a second headline line.",
                "Rewrite the subhead in at most 8 words, or leave it empty.",
            )
        )
    return issues


def sheet_issues(version):
    """Return major issues for a guide whose reference sheet is too thin or
    whose lines are too long."""
    sheet = version.sheet or []
    issues = []
    if len(sheet) < MIN_SHEET_ITEMS:
        issues.append(
            major_issue(
                f"The reference sheet has {len(sheet)} lines backed by the "
                f"article; a guide needs at least {MIN_SHEET_ITEMS}.",
                "List 4 to 8 commands, settings or names copied exactly as "
                "the article writes them, each with what it does.",
            )
        )
    for item in sheet:
        if word_count(item["detail"]) > DETAIL_WORD_LIMIT:
            issues.append(
                major_issue(
                    f"The sheet line for '{item['term']}' is too long to scan.",
                    f"Say what '{item['term']}' does in at most 12 words.",
                )
            )
    return issues


def figure_and_takeaway_issues(version):
    """Return major issues for a figure value or takeaway that is too long."""
    issues = []
    if len((version.figure or {}).get("value", "")) > FIGURE_VALUE_LIMIT:
        issues.append(
            major_issue(
                "The figure's value is too long to show as one big number.",
                "Make the figure value at most 12 characters, such as 50% or $2.1B.",
            )
        )
    if word_count(version.takeaway) > TAKEAWAY_WORD_LIMIT:
        issues.append(
            major_issue(
                "The takeaway is too long for the closing slide.",
                "Rewrite the takeaway in at most 20 words.",
            )
        )
    return issues
