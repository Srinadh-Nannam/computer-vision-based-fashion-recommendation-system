from django.conf import settings
from django.db import models
from django.urls import reverse


class Application(models.Model):
    class Status(models.TextChoices):
        APPLIED = "applied", "Applied"
        INTERVIEW = "interview", "Interview"
        SELECTED = "selected", "Selected"
        REJECTED = "rejected", "Rejected"

        REJECTED = "rejected1", "Rejected1"
        ON_HOLD = "on_hold", "On hold"
        ON_HOLD = "on_hold1", "On hold1"

    class JobType(models.TextChoices):
        FULL_TIME = "full_time", "Full time"
        PART_TIME = "part_time", "Part time"
        CONTRACT = "contract", "Contract"
        INTERNSHIP = "internship", "Internship"
        FREELANCE = "freelance", "Freelance"

    class WorkMode(models.TextChoices):
        ONSITE = "onsite", "On-site"
        HYBRID = "hybrid", "Hybrid"
        REMOTE = "remote", "Remote"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="applications")
    company_name = models.CharField(max_length=120)
    job_title = models.CharField(max_length=120)
    location = models.CharField(max_length=120, blank=True)
    job_type = models.CharField(max_length=20, choices=JobType.choices, default=JobType.FULL_TIME)
    work_mode = models.CharField(max_length=20, choices=WorkMode.choices, default=WorkMode.HYBRID)
    salary = models.CharField(max_length=80, blank=True)
    applied_date = models.DateField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.APPLIED)
    job_url = models.URLField(blank=True)
    description = models.TextField(blank=True)
    recruiter_name = models.CharField(max_length=120, blank=True)
    recruiter_email = models.EmailField(blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-applied_date", "-created_at"]

    def __str__(self):
        return f"{self.job_title} at {self.company_name}"

    def get_absolute_url(self):
        return reverse("application_detail", kwargs={"pk": self.pk})


class Interview(models.Model):
    class Status(models.TextChoices):
        SCHEDULED = "scheduled", "Scheduled"
        COMPLETED = "completed", "Completed"
        CANCELLED = "cancelled", "Cancelled"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="interviews")
    application = models.ForeignKey(
        Application, on_delete=models.CASCADE, related_name="interviews"
    )
    interview_date = models.DateField()
    interview_time = models.TimeField()
    round_name = models.CharField(max_length=100)
    mode = models.CharField(max_length=80, blank=True)
    meeting_link = models.URLField(blank=True)
    interviewer_name = models.CharField(max_length=120, blank=True)
    interviewer_email = models.EmailField(blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.SCHEDULED)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["interview_date", "interview_time"]

    def __str__(self):
        return f"{self.round_name} — {self.application.company_name}"


class Profile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile")
    phone = models.CharField(max_length=30, blank=True)
    location = models.CharField(max_length=120, blank=True)

    def __str__(self):
        return f"{self.user.username}'s profile"


class Notification(models.Model):
    class Kind(models.TextChoices):
        INTERVIEW = "interview", "Interview reminder"
        FOLLOW_UP = "follow_up", "Follow-up"
        UPDATE = "update", "Application update"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notifications")
    kind = models.CharField(max_length=20, choices=Kind.choices, default=Kind.UPDATE)
    title = models.CharField(max_length=160)
    message = models.CharField(max_length=300)
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)
    application = models.ForeignKey(
        Application, on_delete=models.CASCADE, null=True, blank=True, related_name="notifications"
    )

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title
