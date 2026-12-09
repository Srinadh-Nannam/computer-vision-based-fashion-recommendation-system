from django.contrib import admin

from .models import Application, Interview, Notification, Profile


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ("company_name", "job_title", "user", "applied_date", "status")
    list_filter = ("status", "job_type", "work_mode")
    search_fields = ("company_name", "job_title", "user__username")


@admin.register(Interview)
class InterviewAdmin(admin.ModelAdmin):
    list_display = ("application", "interview_date", "interview_time", "status", "user")
    list_filter = ("status", "mode")


admin.site.register(Profile)
admin.site.register(Notification)
