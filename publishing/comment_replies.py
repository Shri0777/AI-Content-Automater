"""Answer comments that ask for a post's links with one private message.

Many reference posts end with "comment a word and I'll send you the links"
(design/reference-posts-plan.md). A plan with comment_replies on does the
same: its captions ask for the plan's keyword (publishing/services.py), and
every few minutes this file reads the comments on the plan's recent posts.
Each comment that has the keyword as a word, in any case, gets one private
message with the post's links: a roundup's repositories, then the source.

The platform's rules come first (social/facebook_publisher.py has Meta's):
- one private message a comment, so each comment is saved before it is
  answered and never answered again, even after a crash;
- only within REPLY_WINDOW of the comment;
- only from accounts linked with leave to send messages.
MAX_REPLIES_A_DAY is our own cap per account, so a busy post cannot turn an
account into a message cannon.
"""

import re
from datetime import timedelta

from django.utils import timezone

from core.errors import ProviderError
from publishing.models import CommentReply, Publication
from social.platforms import publisher_for_account

# Meta allows a private reply within 7 days of the comment.
REPLY_WINDOW = timedelta(days=7)
MAX_REPLIES_A_DAY = 100
MAX_MESSAGE_LENGTH = 1000
MAX_COMMENT_TEXT = 300
DEFAULT_REPLY_OPENING = "Thanks for asking! Here are the links from the post:"


def reply_ask(post, account):
    """Return the caption line asking for the keyword, or "" when the plan
    does not answer comments or this account cannot reply privately."""
    if not post.plan.comment_replies:
        return ""
    if not publisher_for_account(account).can_reply_privately(account):
        return ""
    return f"Comment {post.plan.reply_keyword} to get the links in a private message."


def asks_for_links(text, keyword):
    """Return True if text has keyword as a word of its own, in any case."""
    pattern = rf"(?<![\w]){re.escape(keyword)}(?![\w])"
    return re.search(pattern, text or "", re.IGNORECASE) is not None


def link_lines(version):
    """Return a version's items that have links, as numbered lines."""
    lines = []
    for item in version.items or []:
        if item.get("link"):
            lines.append(f"{len(lines) + 1}. {item['name']}: {item['link']}")
    return lines


def reply_text(publication):
    """Return the private message for a publication's post: the plan's
    opening line, the items' links and the source, within the length cap."""
    post = publication.post
    opening = post.plan.reply_opening or DEFAULT_REPLY_OPENING
    source = ""
    if post.article is not None:
        source = f"Source: {post.article.source_name}, {post.article.url}"
    lines = link_lines(publication.version)
    while True:
        text = "\n\n".join(part for part in [opening, "\n".join(lines), source] if part)
        if len(text) <= MAX_MESSAGE_LENGTH or not lines:
            return text[:MAX_MESSAGE_LENGTH]
        lines = lines[:-1]


def recent_publications(now):
    """Return published posts of plans that answer comments, still inside
    the reply window, on accounts that still exist."""
    return Publication.objects.filter(
        status="published",
        published_at__gte=now - REPLY_WINDOW,
        post__plan__comment_replies=True,
        account__isnull=False,
    ).select_related("post__plan", "post__article", "account", "version")


def replies_left_today(account, now):
    """Return how many more private messages the account may send today."""
    sent_today = CommentReply.objects.filter(
        publication__account=account,
        created_at__date=now.date(),
        status__in=["sending", "sent"],
    ).count()
    return MAX_REPLIES_A_DAY - sent_today


def wanted_comments(comments, keyword, now):
    """Return the comments that ask for the links and can still be answered."""
    wanted = []
    for comment in comments:
        too_old = comment["created_at"] and now - comment["created_at"] > REPLY_WINDOW
        if asks_for_links(comment["text"], keyword) and not too_old:
            wanted.append(comment)
    return wanted


def send_reply(publisher, publication, comment, text):
    """Save the comment, then answer it once; return True if it was sent.

    A comment saved already (by an earlier or a parallel check) is skipped.
    """
    reply, created = CommentReply.objects.get_or_create(
        publication=publication,
        comment_id=comment["id"],
        defaults={"comment_text": (comment["text"] or "")[:MAX_COMMENT_TEXT]},
    )
    if not created:
        return False
    try:
        reply.message_id = publisher.send_private_reply(
            publication.account, comment["id"], text
        )
        reply.status = "sent"
    except ProviderError as error:
        reply.status = "failed"
        reply.error = str(error)[:500]
    reply.save(update_fields=["message_id", "status", "error"])
    return reply.status == "sent"


def answer_comments(publication, now):
    """Answer the publication's comments that ask for the links; return how
    many private messages were sent."""
    account = publication.account
    publisher = publisher_for_account(account)
    if account.status != "active" or not publisher.can_reply_privately(account):
        return 0
    try:
        comments = publisher.fetch_comments(account, publication.external_id)
    except ProviderError:
        # Tried again at the next check; nothing was sent.
        return 0
    sent = 0
    keyword = publication.post.plan.reply_keyword
    for comment in wanted_comments(comments, keyword, now):
        if replies_left_today(account, now) <= 0:
            break
        if send_reply(publisher, publication, comment, reply_text(publication)):
            sent = sent + 1
    return sent


def reply_to_comments():
    """Answer new comments asking for the links on every recent post; return
    how many private messages were sent."""
    now = timezone.now()
    sent = 0
    for publication in recent_publications(now):
        sent = sent + answer_comments(publication, now)
    return sent


def reply_summary(publication):
    """Return {"sent", "failed", "error"}: what the publication's comment
    replies came to, for the post page."""
    replies = list(publication.comment_replies.all())
    failed = [reply for reply in replies if reply.status == "failed"]
    return {
        "sent": len([reply for reply in replies if reply.status == "sent"]),
        "failed": len(failed),
        "error": failed[-1].error if failed else "",
    }
