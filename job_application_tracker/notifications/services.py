from datetime import datetime, time

from django.utils import timezone

from notifications.models import Notification


def sync_follow_up_notification(application):
    pending = Notification.objects.filter(
        user=application.user, application=application, kind=Notification.Kind.FOLLOW_UP, is_read=False
    )
    pending.delete()
    if application.follow_up_date:
        due_at = timezone.make_aware(
            datetime.combine(application.follow_up_date, time.min),
            timezone.get_current_timezone(),
        )
        Notification.objects.create(
            user=application.user,
            application=application,
            kind=Notification.Kind.FOLLOW_UP,
            title=f"Follow up with {application.company_name}",
            message=f"Follow up about your {application.job_title} application.",
            due_at=due_at,
        )


def sync_interview_notification(interview):
    pending = Notification.objects.filter(
        user=interview.application.user,
        interview=interview,
        kind=Notification.Kind.INTERVIEW,
        is_read=False,
    )
    pending.delete()
    if interview.status == interview.Status.SCHEDULED:
        due_at = timezone.make_aware(
            datetime.combine(interview.scheduled_date, interview.scheduled_time),
            timezone.get_current_timezone(),
        )
        Notification.objects.create(
            user=interview.application.user,
            application=interview.application,
            interview=interview,
            kind=Notification.Kind.INTERVIEW,
            title=f"{interview.round_name} at {interview.application.company_name}",
            message=f"Interview for {interview.application.job_title} is scheduled.",
            due_at=due_at,
        )
