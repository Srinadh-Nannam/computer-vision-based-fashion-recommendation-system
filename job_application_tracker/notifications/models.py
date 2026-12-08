from django.conf import settings
from django.db import models


class Notification(models.Model):
    class Kind(models.TextChoices):
        INTERVIEW = "interview", "Interview reminder"
        FOLLOW_UP = "follow_up", "Application follow-up"
        GENERAL = "general", "General"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notifications")
    application = models.ForeignKey(
        "applications.JobApplication", on_delete=models.SET_NULL, blank=True, null=True, related_name="notifications"
    )
    interview = models.ForeignKey(
        "interviews.Interview", on_delete=models.SET_NULL, blank=True, null=True, related_name="notifications"
    )
    kind = models.CharField(max_length=20, choices=Kind.choices, default=Kind.GENERAL)
    title = models.CharField(max_length=180)
    message = models.TextField(blank=True)
    due_at = models.DateTimeField(blank=True, null=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    read_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        ordering = ("is_read", "due_at", "-created_at")

    def __str__(self):
        return self.title
