"""A fake social network for demo mode and tests.

It never contacts the internet. "Publishing" just invents a post id; the
Publication row saved by publishing/services.py is the record of the post.
Every demo post gets the same two invented comments, one asking for the
links, so comment replies (publishing/comment_replies.py) can be seen
working in demo mode.
"""

import uuid

from django.utils import timezone

from social.publishers import Publisher

DEMO_COMMENTS = [
    ("asks", "LINK please! Saving this one."),
    ("praises", "Great list, thanks."),
]


class DemoPublisher(Publisher):
    """Pretends to publish a post and returns a made-up post id."""

    supports_comment_replies = True

    def publish(self, account, content):
        """Return a new fake post id, as a real platform would."""
        return f"demo-post-{uuid.uuid4().hex[:12]}"

    def fetch_comments(self, account, external_id):
        """Return the two invented comments of a demo post."""
        comments = []
        for name, text in DEMO_COMMENTS:
            comments.append(
                {
                    "id": f"{external_id}-{name}",
                    "text": text,
                    "created_at": timezone.now(),
                }
            )
        return comments

    def send_private_reply(self, account, comment_id, text):
        """Return a made-up message id; nothing is sent."""
        return f"demo-message-{uuid.uuid4().hex[:12]}"
