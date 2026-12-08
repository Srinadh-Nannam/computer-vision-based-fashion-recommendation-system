from django.contrib import admin
from interviews.models import Interview


@admin.register(Interview)
class InterviewAdmin(admin.ModelAdmin):
    list_display = ("application", "round_name", "scheduled_date", "scheduled_time", "status")
    list_filter = ("status", "scheduled_date")
