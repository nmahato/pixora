from django.db import models


class VideoJob(models.Model):
    STATUS_CHOICES = [
        ("queued", "Queued"),
        ("running", "Running"),
        ("completed", "Completed"),
        ("failed", "Failed"),
    ]
    TRIGGER_CHOICES = [
        ("ondemand", "On demand"),
        ("daily", "Daily automation"),
    ]

    title = models.CharField(max_length=160)
    theme = models.CharField(max_length=120)
    prompt = models.TextField(blank=True)
    voiceover = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="queued")
    trigger = models.CharField(max_length=20, choices=TRIGGER_CHOICES, default="ondemand")
    output_file = models.FileField(upload_to="videos/", blank=True, null=True)
    metadata = models.JSONField(default=dict, blank=True)
    error = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    completed_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.title} ({self.status})"
