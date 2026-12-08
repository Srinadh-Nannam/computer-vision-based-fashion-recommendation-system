from django.contrib import admin
from notifications.models import Notification


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ("title", "user", "kind", "due_at", "is_read")
    list_filter = ("kind", "is_read")
    search_fields = ("title", "user__username")
