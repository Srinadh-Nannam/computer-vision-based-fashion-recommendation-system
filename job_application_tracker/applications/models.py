from django.conf import settings
from django.db import models
from django.urls import reverse


class JobApplication(models.Model):
    class Status(models.TextChoices):
        APPLIED = "applied", "Applied"
        INTERVIEW = "interview", "Interview"
        SELECTED = "selected", "Selected"
        REJECTED = "rejected", "Rejected"
        ON_HOLD = "on_hold", "On Hold"

    class JobType(models.TextChoices):
        FULL_TIME = "full_time", "Full-time"
        PART_TIME = "part_time", "Part-time"
        CONTRACT = "contract", "Contract"
        INTERNSHIP = "internship", "Internship"
        TEMPORARY = "temporary", "Temporary"
        OTHER = "other", "Other"

    class WorkMode(models.TextChoices):
        ONSITE = "onsite", "On-site"
        HYBRID = "hybrid", "Hybrid"
        REMOTE = "remote", "Remote"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="job_applications")
    company_name = models.CharField(max_length=160)
    job_title = models.CharField(max_length=160)
    location = models.CharField(max_length=160, blank=True)
    job_type = models.CharField(max_length=20, choices=JobType.choices, default=JobType.FULL_TIME)
    work_mode = models.CharField(max_length=20, choices=WorkMode.choices, default=WorkMode.ONSITE)
    salary = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)
    applied_date = models.DateField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.APPLIED)
    description = models.TextField(blank=True)
    application_url = models.URLField(blank=True)
    recruiter_name = models.CharField(max_length=160, blank=True)
    recruiter_email = models.EmailField(blank=True)
    notes = models.TextField(blank=True)
    follow_up_date = models.DateField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ("-applied_date", "-created_at")
        indexes = [models.Index(fields=("user", "status")), models.Index(fields=("user", "applied_date"))]

    def __str__(self):
        return f"{self.job_title} at {self.company_name}"

    def get_absolute_url(self):
        return reverse("application_detail", kwargs={"pk": self.pk})
