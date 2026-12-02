"""The base class for a text model (the AI that writes and checks posts).

This is the adapter pattern. Each provider is one subclass that only knows
how to send messages and get text back: its ask() method. Everything else
is shared and lives here: building prompts (studio/prompts.py), reading the
JSON answer, checking it (studio/model_outputs.py) and asking once more if
it does not fit.

Providers: openai_compatible.py, anthropic_text.py and demo/text_model.py.
studio.providers.get_text_model() picks the right one for a credential.
"""

import json

from core.errors import ProviderError, ProviderKeyRejected
from studio.guards import neutralise_tags
from studio.model_outputs import (
    ArticleScoresOutput,
    DraftOutput,
    ImagePromptOutput,
    ReviewOutput,
)
from studio.post_content import finished_post
from studio.prompts import (
    ARTICLE_SCORES_PROMPT,
    IMAGE_PROMPT_PROMPT,
    MAX_ARTICLE_CHARACTERS,
    REPAIR_MESSAGE,
    SCORING_ARTICLE_CHARACTERS,
    correct_prompt,
    draft_prompt,
    review_prompt,
)


def read_json_answer(answer, output_class):
    """Return (checked data, "") or (None, a description of the problem)."""
    start = answer.find("{")
    end = answer.rfind("}")
    if start == -1 or end < start:
        return None, "it did not contain a JSON object"
    try:
        data = json.loads(answer[start : end + 1])
    except ValueError:
        return None, "the JSON could not be read"
    checker = output_class(data=data)
    if not checker.is_valid():
        return None, f"some fields were wrong: {json.dumps(checker.errors)[:300]}"
    return checker.validated_data, ""


def article_values(article):
    """Return the article details the prompts fill in."""
    return {
        "title": neutralise_tags(article.title),
        "text": neutralise_tags(article.text[:MAX_ARTICLE_CHARACTERS]),
        "source_name": article.source_name,
        "url": article.url,
    }


def numbered_articles(articles):
    """Return the shortlist as numbered <article> blocks for the scoring prompt."""
    blocks = []
    for number, article in enumerate(articles, start=1):
        text = neutralise_tags(article.text[:SCORING_ARTICLE_CHARACTERS])
        title = neutralise_tags(article.title)
        blocks.append(
            f'<article number="{number}">\n{title}\n'
            f"Source: {article.source_name}\n\n{text}\n</article>"
        )
    return "\n\n".join(blocks)


def numbered_points(points):
    """Return points as "1. ..." lines for a prompt ("(none)" if empty)."""
    lines = []
    for number, point in enumerate(points, start=1):
        lines.append(f"{number}. {point}")
    return "\n".join(lines) or "(none)"


def describe_extras(version):
    """Return the figure, quote, takeaway and sheet as lines for a prompt."""
    figure = version.figure or {}
    quote = version.quote or {}
    lines = [
        f"Subhead: {version.subhead or '(none)'}",
        f"Figure: {figure.get('value', '(none)')} {figure.get('label', '')}",
        f"Quote: {quote.get('text', '(none)')} {quote.get('speaker', '')}",
        f"Takeaway: {version.takeaway or '(none)'}",
    ]
    for bar in figure.get("compare") or []:
        lines.append(f"Figure bar: {bar['label']} = {bar['display']}")
    for item in version.sheet or []:
        lines.append(f"Sheet: {item['term']} - {item['detail']}")
    return "\n".join(lines + describe_guide(version))


def describe_guide(version):
    """Return a guide's kind, items or steps and table as lines for a prompt."""
    if not version.guide_kind:
        return []
    lines = [f"Guide kind: {version.guide_kind}"]
    for number, item in enumerate(version.items or [], start=1):
        chips = []
        for chip in item.get("chips", []):
            chips.append(f"{chip['label']} {chip['value']}")
        checks = "; ".join(item.get("checks", []))
        lines.append(
            f"Item {number}: {item['name']} - {item['detail']}"
            f" [chips: {', '.join(chips) or 'none'}] [checks: {checks or 'none'}]"
        )
    table = version.table or {}
    if table.get("columns"):
        lines.append("Table columns: " + " | ".join(table["columns"]))
    for row in table.get("rows", []):
        lines.append("Table row: " + " | ".join(row))
    return lines


def describe_issues(issues):
    """Return the review's issues as a short numbered list of notes."""
    lines = []
    for number, issue in enumerate(issues, start=1):
        lines.append(
            f"{number}. ({issue['severity']}) {issue['problem']} "
            f"Fix: {issue.get('fix_instruction') or 'use your judgement'}"
        )
    if not lines:
        return "Make the post clearer and more engaging, staying accurate."
    return "\n".join(lines)


class TextModel:
    """The base class every text model follows."""

    def __init__(self, credential, api_key):
        self.credential = credential
        self.api_key = api_key
        # Added up over every request, then saved on the GenerationStep.
        self.input_tokens = 0
        self.output_tokens = 0
        self.prompt_versions = []

    def ask(self, system, messages):
        """Send a system prompt and messages; return the reply text.

        messages is a list of {"role": "user" or "assistant", "content": text}.
        Each provider adds the tokens it used to input_tokens and
        output_tokens.
        """
        raise NotImplementedError("Each text model must define ask().")

    def check_connection(self):
        """Make a small request that proves the key and model work."""
        raise NotImplementedError("Each text model must define check_connection().")

    def describe(self):
        """Return the provider and model, for example "anthropic:claude-opus-5-5"."""
        return f"{self.credential.adapter}:{self.credential.model_name}"

    def ask_safely(self, system, messages):
        """Call ask(), noting which credential a rejected key belongs to."""
        try:
            return self.ask(system, messages)
        except ProviderKeyRejected as error:
            error.credential = self.credential
            raise

    def ask_for_json(self, prompt, values, output_class):
        """Ask with one of the prompts and return its checked JSON answer."""
        self.prompt_versions.append(prompt["version"])
        messages = [{"role": "user", "content": prompt["user"].format_map(values)}]
        problem = ""
        for _ in range(2):
            answer = self.ask_safely(prompt["system"], messages)
            result, problem = read_json_answer(answer, output_class)
            if problem == "":
                return result
            messages = messages + [
                {"role": "assistant", "content": answer or "(empty answer)"},
                {"role": "user", "content": REPAIR_MESSAGE.format(problem=problem)},
            ]
        raise ProviderError(f"The text model did not give a usable answer: {problem}")

    def score_articles(self, articles, requirements):
        """Return one score dict per article: number, relevance, credibility,
        novelty, usefulness, lasting and verifiable. Numbers start at 1, in
        the order given."""
        values = {
            "requirements": requirements or "(nothing specific)",
            "articles": numbered_articles(articles),
        }
        result = self.ask_for_json(ARTICLE_SCORES_PROMPT, values, ArticleScoresOutput)
        scores = []
        for score in result["scores"]:
            scores.append(dict(score))
        return scores

    def write_post(self, article, requirements, post_format="news"):
        """Return the post's content (studio/post_content.py); the caption
        credits the source. post_format is "news", "guide" or "roundup"."""
        values = article_values(article)
        values["requirements"] = requirements or "(nothing specific)"
        prompt = draft_prompt(post_format)
        result = self.ask_for_json(prompt, values, DraftOutput)
        return finished_post(result, article, post_format)

    def correct_post(self, article, requirements, version, issues, post_format="news"):
        """Return corrected content (as write_post) following the issues."""
        values = article_values(article)
        values["requirements"] = requirements or "(nothing specific)"
        values["headline"] = version.headline
        values["points"] = numbered_points(version.points)
        values["extras"] = describe_extras(version)
        values["caption"] = version.caption
        values["notes"] = describe_issues(issues)
        prompt = correct_prompt(post_format)
        result = self.ask_for_json(prompt, values, DraftOutput)
        return finished_post(result, article, post_format)

    def write_image_prompt(self, article, headline):
        """Return a prompt for the image model. It asks for no written words."""
        values = article_values(article)
        values["headline"] = headline
        result = self.ask_for_json(IMAGE_PROMPT_PROMPT, values, ImagePromptOutput)
        return result["prompt"]

    def review_post(self, article, version):
        """Return {"scores": {...}, "issues": [...]} for a written version.

        A guide or roundup (it has a guide_kind) gets its own review prompt.
        """
        values = article_values(article)
        values["headline"] = version.headline
        values["points"] = numbered_points(version.points)
        values["extras"] = describe_extras(version)
        values["caption"] = version.caption
        post_format = version.post.format if version.guide_kind else "news"
        prompt = review_prompt(post_format)
        result = self.ask_for_json(prompt, values, ReviewOutput)
        issues = []
        for issue in result["issues"]:
            issues.append(dict(issue))
        return {"scores": dict(result["scores"]), "issues": issues}
