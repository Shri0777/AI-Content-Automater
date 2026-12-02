"""What a publication looks like in the API."""

from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from publishing.comment_replies import reply_summary
from publishing.models import Publication


class ReplySummarySerializer(serializers.Serializer):
    """What a publication's comment replies came to."""

    sent = serializers.IntegerField()
    failed = serializers.IntegerField()
    # Why the last failed reply failed, in plain words ("" if none failed).
    error = serializers.CharField()


class PublicationSerializer(serializers.ModelSerializer):
    """Where a post was sent and what happened."""

    account_name = serializers.CharField(
        source="account.display_name", default=None, read_only=True
    )
    platform = serializers.CharField(
        source="account.platform", default=None, read_only=True
    )
    # How many comments asking for the links were answered privately.
    comment_replies = serializers.SerializerMethodField()

    class Meta:
        model = Publication
        fields = [
            "id",
            "account_name",
            "platform",
            "status",
            "external_id",
            "error",
            "demo_mode",
            "published_at",
            "resolved_by",
            "comment_replies",
        ]
        read_only_fields = fields

    @extend_schema_field(ReplySummarySerializer)
    def get_comment_replies(self, publication):
        """Return {"sent", "failed", "error"} for the post page."""
        return reply_summary(publication)


class ResolveSerializer(serializers.Serializer):
    """The owner's answer about a post we could not confirm."""

    outcome = serializers.ChoiceField(choices=["published", "not_published"])
    # The post's id on the platform, if the owner can see it (optional).
    external_id = serializers.CharField(max_length=200, required=False, default="")
