from django.contrib import admin

from .models import VideoJob


@admin.register(VideoJob)
class VideoJobAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "theme", "status", "trigger", "created_at")
    list_filter = ("status", "trigger", "created_at")
    search_fields = ("title", "theme")
