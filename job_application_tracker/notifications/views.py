from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from notifications.models import Notification


@login_required
def notification_list(request):
    notifications = Notification.objects.filter(user=request.user).select_related("application", "interview")
    return render(request, "notifications/notification_list.html", {
        "notifications": notifications,
        "now": timezone.now(),
    })


@login_required
def mark_notification_read(request, pk):
    if request.method != "POST":
        return redirect("notification_list")
    notification = get_object_or_404(Notification, pk=pk, user=request.user)
    if not notification.is_read:
        notification.is_read = True
        notification.read_at = timezone.now()
        notification.save(update_fields=("is_read", "read_at"))
    messages.success(request, "Notification marked as read.")
    return redirect("notification_list")


@login_required
def mark_all_read(request):
    if request.method == "POST":
        Notification.objects.filter(user=request.user, is_read=False).update(
            is_read=True, read_at=timezone.now()
        )
        messages.success(request, "All notifications marked as read.")
    return redirect("notification_list")
