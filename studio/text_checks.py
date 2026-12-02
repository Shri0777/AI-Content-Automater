"""Small text helpers the plain-code checks share: shortening at a word,
counting words, comparing text with the article and finding its numbers.

studio/post_content.py checks news (figures, quotes) and
studio/guide_content.py checks guides (sheets, items, tables) with them.
"""

import re

NUMBER_PATTERN = re.compile(r"\d+(?:[.,]\d+)*")
QUOTE_MARKS = {"“": '"', "”": '"', "‘": "'", "’": "'"}


def trim_words(text, max_length):
    """Return text cut to max_length at a word boundary, ending with "…"."""
    text = " ".join(text.split())
    if len(text) <= max_length:
        return text
    cut = text[: max_length - 1].rsplit(" ", 1)[0]
    return cut.rstrip(" ,;:-") + "…"


def word_count(text):
    """Return the number of words in text."""
    return len(text.split())


def numbers_in(text):
    """Return the numbers written in text, without thousands commas."""
    numbers = []
    for found in NUMBER_PATTERN.findall(text):
        numbers.append(found.replace(",", ""))
    return numbers


def uses_article_numbers(text, article_numbers):
    """Return True if text has a number and every number is in the article."""
    numbers = numbers_in(text)
    if not numbers:
        return False
    for number in numbers:
        if number not in article_numbers:
            return False
    return True


def comparable(text):
    """Return text with plain quote marks, single spaces and lower case."""
    for curly, plain in QUOTE_MARKS.items():
        text = text.replace(curly, plain)
    return " ".join(text.split()).lower()


def found_in(text, article):
    """Return True if text (without code marks, quotes or a final full stop)
    is in the article, which must already be comparable()."""
    words = comparable(text).strip("`'\" ").rstrip(".,;:")
    return bool(words) and words in article
