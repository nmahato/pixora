from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from .models import VideoJob


class VideoJobSerializer(serializers.ModelSerializer):
    video_url = serializers.SerializerMethodField()

    class Meta:
        model = VideoJob
        fields = [
            "id",
            "title",
            "theme",
            "prompt",
            "voiceover",
            "status",
            "trigger",
            "video_url",
            "metadata",
            "error",
            "created_at",
            "updated_at",
            "completed_at",
        ]
        read_only_fields = ["status", "trigger", "video_url", "metadata", "error", "created_at", "updated_at", "completed_at"]

    @extend_schema_field(serializers.URLField(allow_null=True))
    def get_video_url(self, obj):
        if not obj.output_file:
            return None
        request = self.context.get("request")
        url = obj.output_file.url
        return request.build_absolute_uri(url) if request else url


class CreateVideoJobSerializer(serializers.Serializer):
    title = serializers.CharField(max_length=160, default="Pixora Motivational Reel")
    theme = serializers.CharField(max_length=120, default="Focus")
    prompt = serializers.CharField(required=False, allow_blank=True)
    voiceover = serializers.CharField(required=False, allow_blank=True)
    trigger = serializers.ChoiceField(choices=["ondemand", "daily"], default="ondemand")
