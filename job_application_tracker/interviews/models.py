from django.db import models


class Interview(models.Model):
    class Status(models.TextChoices):
        SCHEDULED = "scheduled", "Scheduled"
        COMPLETED = "completed", "Completed"
        CANCELLED = "cancelled", "Cancelled"

    application = models.ForeignKey("applications.JobApplication", on_delete=models.CASCADE, related_name="interviews")
    scheduled_date = models.DateField()
    scheduled_time = models.TimeField()
    round_name = models.CharField(max_length=100, default="Interview")
    meeting_link = models.URLField(blank=True)
    interviewer = models.CharField(max_length=160, blank=True)
    interviewer_details = models.CharField(max_length=240, blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.SCHEDULED)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("scheduled_date", "scheduled_time")

    def __str__(self):
        return f"{self.round_name} - {self.application}"
