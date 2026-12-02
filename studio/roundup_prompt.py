"""What the text model is asked for when it writes a roundup.

A roundup's "article" is a numbered list of GitHub repositories, each with
its link, description, stars, licence, language and last update
(newsroom/roundups.py). The model picks the repositories and writes one
line about each; the app copies the proof chips from each repository's own
record and drops any item that does not name one (studio/roundup_items.py).
studio/prompts.py adds this to its writers, shapes and review questions.
"""

ROUNDUP_WRITER = (
    "You turn a list of open-source repositories found on GitHub into a "
    "roundup: a social media post people save so they can try the tools "
    "later."
)

ROUNDUP_SHAPE = (
    "Reply with one JSON object only: no other text, no code fences. The "
    "object has these keys. "
    '"headline": the cover slide, at most 12 words and 80 characters: the '
    "number of repositories you chose, what they are and what the reader "
    'gains, such as "6 open-source tools for running AI on your laptop". '
    'Say "open-source", never "free". "subhead": "" or at most 8 words '
    'drawn in a softer colour under the headline. "guide_kind": "list". '
    '"items": 3 to 8 of the listed repositories, the most useful for what '
    'the account owner wants first, each {"name": the repository\'s full '
    'name exactly as listed, such as "ollama/ollama"; "detail": what it '
    "does for the reader, at most 14 words, saying only what that "
    'repository\'s own description says; "chips": []; "checks": []}. The '
    "app adds each repository's stars, licence and language. Leave out a "
    "repository that is a list of links or does not fit the topic. "
    '"sheet": []. "table": null. "points": 0 to 2 tips on choosing between '
    'them, each 15 to 25 words, only from the list. "figure": null. '
    '"quote": null. "takeaway": one sentence of at most 20 words on who '
    'these suit. "caption": one hook line of at most 25 words that opens '
    "with the payoff, then up to 3 hashtags; the app adds the numbered "
    "list with links, a save line and the source."
)

# The review's grounding question, made strict for a roundup.
ROUNDUP_GROUNDING = (
    "Each item's line must be backed by that same repository's own "
    "description, not another's."
)
