"""Database tables for content plans, their topics and their schedules.

A plan says what to post about (its topics and free-text requirements),
where to post (linked social accounts), how posts are approved and when to
post (schedule rules). Each rule is turned into PostSlot rows, one per
planned post, by planning/schedule.py; planning/dispatcher.py starts them.
"""

import uuid

from django.conf import settings
from django.db import models

# "auto" posts without asking only when the auto-post gate allows it
# (publishing/gate.py): a clean review and a high enough score. Anything
# else still waits for the user's approval.
APPROVAL_MODE_CHOICES = [
    ("manual", "I approve every post"),
    ("auto", "Post automatically when the review is clean"),
]

# The lowest total review score (6 scores of 1 to 5, so 6 to 30) a post may
# have and still be posted automatically.
DEFAULT_AUTO_POST_MIN_SCORE = 26

DEFAULT_AI_LABEL = "Made with AI assistance."

# Comment replies: the word a comment must contain to get the links.
DEFAULT_REPLY_KEYWORD = "LINK"

# The background colour of a plan's slides: deep blue. Text colours are
# chosen from it so they always stay readable (studio/palette.py).
DEFAULT_BRAND_COLOUR = "#0E1634"

# How the slides look: the brand colour as the background, or light paper
# with the brand colour as the accent (studio/palette.py).
SLIDE_THEME_CHOICES = [
    ("brand", "Your colour as the background"),
    ("paper", "Light paper, your colour for accents"),
]

# What happens to a post still waiting for approval when its time has passed.
ON_MISSED_APPROVAL_CHOICES = [
    ("expire", "Drop it (old news loses its value)"),
    ("hold", "Keep it; publish as soon as I approve"),
]


class ContentPlan(models.Model):
    """What to post about, where, and how posts are approved."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    name = models.CharField(max_length=100)
    # Free text that guides which news is chosen and how posts are written.
    requirements = models.TextField(blank=True)
    approval_mode = models.CharField(
        max_length=20, choices=APPROVAL_MODE_CHOICES, default="manual"
    )
    auto_post_min_score = models.PositiveIntegerField(
        default=DEFAULT_AUTO_POST_MIN_SCORE
    )
    accounts = models.ManyToManyField("social.SocialAccount", blank=True)
    ai_label_enabled = models.BooleanField(default=True)
    ai_label_text = models.CharField(max_length=100, default=DEFAULT_AI_LABEL)
    # Off by default: readers trust posts less when they look AI-made, so a
    # cover is plain type unless the owner asks for AI artwork. With it off,
    # no image model is called and no image key is needed.
    ai_artwork_enabled = models.BooleanField(default=False)
    # When no news is good enough, make a guide from a lasting, useful
    # article instead of skipping the post (newsroom/ranking.py).
    evergreen_fallback = models.BooleanField(default=True)
    # "#RRGGBB": the slides' background colour (or accent on paper), the same
    # on every post.
    brand_colour = models.CharField(max_length=7, default=DEFAULT_BRAND_COLOUR)
    slide_theme = models.CharField(
        max_length=10, choices=SLIDE_THEME_CHOICES, default="brand"
    )
    # The account's name as readers know it, such as "@yourbrand", shown at
    # the top of every slide. Blank shows nothing.
    display_handle = models.CharField(max_length=31, blank=True)
    # End a guide's caption with a bracketed list of search keywords, as
    # some of the reference posts do (design/reference-posts-plan.md). Off
    # by default: whether it helps people find a post is not proven.
    caption_keywords = models.BooleanField(default=False)
    # Also make roundups: a list of open-source repositories from GitHub's
    # search, taking turns with article guides when no news is good enough
    # (newsroom/roundups.py). Off by default: it reads one more outside
    # service.
    github_roundups = models.BooleanField(default=False)
    # Answer comments that say reply_keyword (as a word, any case) with one
    # private message holding the post's links, on platforms that allow it
    # (publishing/comment_replies.py), and ask for that in the caption. Off
    # by default: platforms may show posts asking for comments to fewer
    # people, and Meta must approve the app before it reaches everyone.
    comment_replies = models.BooleanField(default=False)
    reply_keyword = models.CharField(max_length=30, default=DEFAULT_REPLY_KEYWORD)
    # The message's first line; blank uses DEFAULT_REPLY_OPENING.
    reply_opening = models.CharField(max_length=200, blank=True)
    paused = models.BooleanField(default=False)
    # How long before the posting time a post starts being made. It leaves
    # time to approve it, so it is longer than the making itself needs.
    lead_time_minutes = models.PositiveIntegerField(default=60)
    # A post that cannot start within this long after its time is skipped,
    # for example after the server was down, instead of posting stale news.
    max_lateness_minutes = models.PositiveIntegerField(default=30)
    on_missed_approval = models.CharField(
        max_length=10, choices=ON_MISSED_APPROVAL_CHOICES, default="expire"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return self.name


class Topic(models.Model):
    """One subject a plan posts about, for example "AI news"."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    plan = models.ForeignKey(
        ContentPlan, on_delete=models.CASCADE, related_name="topics"
    )
    name = models.CharField(max_length=100)
    # A built-in preset key ("ai_news"), or "custom-<id>" for the user's own
    # topic (newsroom/presets.py get_preset, planning/custom_topics.py).
    preset = models.CharField(max_length=40)
    # A custom topic's words to find in the news, separated by commas.
    search_words = models.CharField(max_length=300, blank=True)
    # The user's own instructions for the AI when writing about this topic.
    instructions = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return f"{self.plan}: {self.name}"


class ScheduleRule(models.Model):
    """When a plan posts: some weekdays, at some local times, in one timezone.

    Times are kept in local time with the timezone's name (for example
    "Asia/Kolkata"), so 09:00 stays 09:00 when the clocks change.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    plan = models.ForeignKey(
        ContentPlan, on_delete=models.CASCADE, related_name="schedule_rules"
    )
    # Weekday numbers, Monday = 0 ... Sunday = 6, for example [0, 2, 4].
    days_of_week = models.JSONField()
    # Local times as "HH:MM" text, for example ["09:00", "18:30"].
    times = models.JSONField()
    timezone = models.CharField(max_length=64)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return f"{self.plan}: {self.days_of_week} at {self.times} ({self.timezone})"


SLOT_STATUS_CHOICES = [
    ("waiting", "Waiting for its time"),
    ("claimed", "Being started by a worker"),
    ("started", "Post started"),
    ("skipped", "Skipped"),
]


class PostSlot(models.Model):
    """One planned post: when it is published and when making it starts."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    plan = models.ForeignKey(
        ContentPlan, on_delete=models.CASCADE, related_name="slots"
    )
    rule = models.ForeignKey(ScheduleRule, on_delete=models.SET_NULL, null=True)
    publish_at = models.DateTimeField()
    generate_at = models.DateTimeField()
    status = models.CharField(
        max_length=10, choices=SLOT_STATUS_CHOICES, default="waiting"
    )
    # A worker that claims a slot holds it until this time. If the worker
    # crashes, the claim runs out and another worker can start the slot.
    claimed_until = models.DateTimeField(null=True, blank=True)
    skip_reason = models.CharField(max_length=40, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["publish_at"]
        constraints = [
            # Making slots twice can never create the same slot twice.
            models.UniqueConstraint(
                fields=["plan", "publish_at"], name="one_slot_per_plan_and_time"
            )
        ]
        indexes = [models.Index(fields=["status", "generate_at"])]

    def __str__(self):
        return f"{self.plan} at {self.publish_at} ({self.status})"
