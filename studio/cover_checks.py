"""Check a guide's cover against the guide and the article, in plain code.

A guide's cover promises a countable payoff ("6 git commands that undo your
mistakes"), so:
- the number on the cover must be the number of items the guide really
  shows, after the lines the article does not back were dropped
  (studio/guide_content.py);
- a list, steps or sheet guide must have a number on its cover (a compare
  guide may name a contrast instead, such as "Paid vs free");
- "free" is only allowed when the article says free, $0 or no cost.

Each problem is a "major" issue, which sends the post back for a rewrite
(studio/verdicts.py). design/reference-posts-plan.md, phase 3, explains why.
"""

import re

from studio.slide_checks import major_issue
from studio.text_checks import comparable

# A whole number on its own: not a price ("$5"), a share ("50%"), a decimal
# ("2.5") or part of a word ("GPT4").
COUNT_PATTERN = re.compile(r"(?<![$€£\w.,])(\d+)(?![\w%]|[.,]\d)")
# Numbers written as words, as some covers do ("Six git commands",
# "Twenty-five shortcuts", "A dozen tools").
ONES = ["one", "two", "three", "four", "five", "six", "seven", "eight", "nine"]
TEENS = ["ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen"]
TEENS += ["sixteen", "seventeen", "eighteen", "nineteen"]
TENS = ["twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty"]
TENS += ["ninety"]
ONES_VALUES = {word: value for value, word in enumerate(ONES, start=1)}
TENS_VALUES = {word: value for value, word in enumerate(TENS, start=2)}
# "One" on its own is left out: a cover uses it as a word ("one place", "the
# one setting") far more often than as a count. It still counts after a ten.
WORD_VALUES = {word: ONES_VALUES[word] for word in ONES[1:]}
WORD_VALUES |= {word: value for value, word in enumerate(TEENS, start=10)}
# A number of four digits or more, such as a year (2027), is not a count.
MAX_COUNT = 1000
# "free" as its own word, not "hands-free" or "freedom".
FREE_PATTERN = re.compile(r"(?<![\w-])free(?![\w-])")
# What the article must say before a cover may call something free.
FREE_IN_ARTICLE = ["free", "$0", "no cost", "costs nothing"]
# What a guide of each kind counts, for the issue's wording.
COUNTED = {
    "list": "items",
    "steps": "steps",
    "sheet": "lines",
    "compare": "table rows",
}


def guide_count(version):
    """Return how many items, steps, lines or table rows the guide shows."""
    kind = version.guide_kind or "sheet"
    if kind == "sheet":
        return len(version.sheet or [])
    if kind == "compare":
        return len((version.table or {}).get("rows", []))
    return len(version.items or [])


def word_counts(headline):
    """Return the counts the headline writes as words: "six", "twenty-five",
    "a dozen" (12) or "half a dozen" (6)."""
    words = re.findall(r"[a-z]+", headline.lower())
    counts = []
    for index, word in enumerate(words):
        before = words[index - 1] if index else ""
        after = words[index + 1] if index + 1 < len(words) else ""
        if word == "dozen":
            half = words[max(index - 2, 0) : index] == ["half", "a"]
            counts.append(6 if half else 12)
        elif word in TENS_VALUES:
            counts.append(TENS_VALUES[word] * 10 + ONES_VALUES.get(after, 0))
        elif word in WORD_VALUES and before not in TENS_VALUES:
            counts.append(WORD_VALUES[word])
    return counts


def cover_counts(headline):
    """Return the counts the headline promises: its whole numbers below
    MAX_COUNT, then the ones it writes as words."""
    counts = []
    for found in COUNT_PATTERN.findall(headline):
        if int(found) < MAX_COUNT:
            counts.append(int(found))
    return counts + word_counts(headline)


def count_issues(version):
    """Return a major issue if the cover's number does not match the guide,
    or if a list, steps or sheet guide has no number on its cover."""
    kind = version.guide_kind or "sheet"
    count = guide_count(version)
    counts = cover_counts(version.headline)
    things = COUNTED[kind]
    if count in counts:
        return []
    if counts:
        return [
            major_issue(
                f"The cover promises {counts[0]} but the guide shows {count} "
                f"{things} (lines the article does not back were removed).",
                f"Change the number on the cover to {count}, the number of "
                f"{things} the guide shows.",
            )
        ]
    if kind == "compare":
        return []
    return [
        major_issue(
            "The cover of a guide has no number, so it does not say what "
            "the swipe pays.",
            f"Start the headline with the number of {things}: {count}.",
        )
    ]


def says_free(version):
    """Return True if the headline or subhead calls something free."""
    words = comparable(f"{version.headline} {version.subhead}")
    return bool(FREE_PATTERN.search(words))


def article_says_free(article_text):
    """Return True if the article says something is free or costs nothing."""
    text = comparable(article_text)
    for phrase in FREE_IN_ARTICLE:
        if phrase == "free" and FREE_PATTERN.search(text):
            return True
        if phrase != "free" and phrase in text:
            return True
    return False


def cover_issues(version, article_text):
    """Return the major issues of a guide's cover (none for news)."""
    if not version.guide_kind:
        return []
    issues = count_issues(version)
    if says_free(version) and not article_says_free(article_text):
        issues.append(
            major_issue(
                'The cover says "free", but the article does not say it is '
                "free or costs nothing.",
                'Remove "free" from the headline and subhead.',
            )
        )
    return issues
