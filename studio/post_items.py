"""PostItem: one record a roundup post is made from.

A roundup gathers several items from their own sources (today: GitHub
repositories, newsroom/github.py) instead of one article. Each item the
post names is checked against its own record (studio/roundup_items.py), and
its proof chips (stars, licence, language) are copied from it, so they are
exactly what the source said when the post was made.

Imported by studio/models.py, so Django finds it with the other tables.
"""

from django.db import models


class PostItem(models.Model):
    """The facts a source gave about one item a roundup may use."""

    post = models.ForeignKey(
        "studio.Post", on_delete=models.CASCADE, related_name="source_items"
    )
    # The order the source ranked them in (most stars first), from 1.
    position = models.PositiveIntegerField()
    # What the item is, the same across posts: "github:owner/name".
    key = models.CharField(max_length=200)
    full_name = models.CharField(max_length=200)
    name = models.CharField(max_length=100)
    url = models.URLField(max_length=500)
    description = models.CharField(max_length=300)
    stars = models.PositiveIntegerField()
    licence = models.CharField(max_length=60)
    language = models.CharField(max_length=60)
    pushed_at = models.DateTimeField()
    fetched_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["position"]
        constraints = [
            models.UniqueConstraint(fields=["post", "key"], name="post_item_once")
        ]

    def __str__(self):
        return f"{self.full_name} for {self.post_id}"
