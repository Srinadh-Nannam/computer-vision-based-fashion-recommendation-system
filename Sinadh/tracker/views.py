import csv
import json
from datetime import date

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import ApplicationForm, InterviewForm, LoginForm, ProfileForm, RegisterForm
from .models import Application, Interview, Notification, Profile


def landing(request):
    return render(request, "landing.html")


class RememberMeLoginView(LoginView):
    authentication_form = LoginForm
    template_name = "accounts/login.html"

    def form_valid(self, form):
        response = super().form_valid(form)
        self.request.session.set_expiry(60 * 60 * 24 * 14 if form.cleaned_data["remember"] else 0)
        return response


def register(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "Your account is ready. Let's find your next opportunity.")
        return redirect("dashboard")
    return render(request, "accounts/register.html", {"form": form})


@login_required
def dashboard(request):
    applications = Application.objects.filter(user=request.user)
    counts = {key: applications.filter(status=key).count() for key, _ in Application.Status.choices}
    today = timezone.localdate()
    interviews = Interview.objects.filter(
        user=request.user, status=Interview.Status.SCHEDULED, interview_date__gte=today
    ).select_related("application")[:4]
    interview_counts = {
        key: Interview.objects.filter(user=request.user, status=key).count()
        for key, _ in Interview.Status.choices
    }

    month_labels, month_values = [], []
    for offset in range(5, -1, -1):
        month_index = today.month - offset
        year = today.year
        while month_index <= 0:
            month_index += 12
            year -= 1
        month_start = date(year, month_index, 1)
        next_month = date(year + (month_index == 12), 1 if month_index == 12 else month_index + 1, 1)
        month_labels.append(month_start.strftime("%b"))
        month_values.append(applications.filter(applied_date__gte=month_start, applied_date__lt=next_month).count())

    unread_count = Notification.objects.filter(user=request.user, is_read=False).count()
    return render(
        request,
        "applications/dashboard.html",
        {
            "applications": applications.select_related("user")[:6],
            "total_count": applications.count(),
            "counts": counts,
            "upcoming_interviews": interviews,
            "month_labels": json.dumps(month_labels),
            "month_values": json.dumps(month_values),
            "status_labels": json.dumps([label for _, label in Application.Status.choices]),
            "status_values": json.dumps([counts[key] for key, _ in Application.Status.choices]),
            "interview_labels": json.dumps([label for _, label in Interview.Status.choices]),
            "interview_values": json.dumps([interview_counts[key] for key, _ in Interview.Status.choices]),
            "unread_count": unread_count,
        },
    )


@login_required
def application_list(request):
    applications = Application.objects.filter(user=request.user)
    search = request.GET.get("q", "").strip()
    status = request.GET.get("status", "")
    job_type = request.GET.get("job_type", "")
    sort = request.GET.get("sort", "-applied_date")
    if search:
        applications = applications.filter(
            Q(company_name__icontains=search)
            | Q(job_title__icontains=search)
            | Q(location__icontains=search)
        )
    if status in Application.Status.values:
        applications = applications.filter(status=status)
    if job_type in Application.JobType.values:
        applications = applications.filter(job_type=job_type)
    if sort not in ("applied_date", "-applied_date", "company_name", "-company_name"):
        sort = "-applied_date"
    applications = Paginator(applications.order_by(sort), 10).get_page(request.GET.get("page"))
    return render(
        request,
        "applications/application_list.html",
        {
            "applications": applications,
            "search": search,
            "selected_status": status,
            "selected_job_type": job_type,
            "sort": sort,
            "status_choices": Application.Status.choices,
            "job_type_choices": Application.JobType.choices,
        },
    )


@login_required
def application_create(request):
    form = ApplicationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        application = form.save(commit=False)
        application.user = request.user
        application.save()
        messages.success(request, "Application added.")
        return redirect(application.get_absolute_url())
    return render(request, "applications/application_form.html", {"form": form, "is_edit": False})


@login_required
def application_detail(request, pk):
    application = get_object_or_404(Application, pk=pk, user=request.user)
    return render(request, "applications/application_detail.html", {"application": application})


@login_required
def application_update(request, pk):
    application = get_object_or_404(Application, pk=pk, user=request.user)
    form = ApplicationForm(request.POST or None, instance=application)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Application updated.")
        return redirect(application.get_absolute_url())
    return render(
        request,
        "applications/application_form.html",
        {"form": form, "is_edit": True, "application": application},
    )


@login_required
@require_POST
def application_delete(request, pk):
    application = get_object_or_404(Application, pk=pk, user=request.user)
    application.delete()
    messages.success(request, "Application deleted.")
    return redirect("application_list")


@login_required
def interview_list(request):
    interviews = Interview.objects.filter(user=request.user).select_related("application")
    today = timezone.localdate()
    return render(
        request,
        "interviews/interview_list.html",
        {
            "upcoming_interviews": interviews.filter(
                status=Interview.Status.SCHEDULED, interview_date__gte=today
            ),
            "past_interviews": interviews.exclude(
                status=Interview.Status.SCHEDULED, interview_date__gte=today
            ),
        },
    )


@login_required
def interview_create(request):
    form = InterviewForm(request.POST or None, user=request.user)
    if request.method == "POST" and form.is_valid():
        interview = form.save(commit=False)
        interview.user = request.user
        interview.save()
        Notification.objects.create(
            user=request.user,
            kind=Notification.Kind.INTERVIEW,
            title="Interview scheduled",
            message=(
                f"{interview.round_name} at {interview.application.company_name} "
                f"on {interview.interview_date:%b %d} at {interview.interview_time:%I:%M %p}."
            ),
            application=interview.application,
        )
        messages.success(request, "Interview scheduled.")
        return redirect("interview_list")
    return render(request, "interviews/interview_form.html", {"form": form})


@login_required
def reports(request):
    applications = Application.objects.filter(user=request.user)
    counts = {key: applications.filter(status=key).count() for key, _ in Application.Status.choices}
    today = timezone.localdate()
    months = []
    for offset in range(5, -1, -1):
        month_index = today.month - offset
        year = today.year
        while month_index <= 0:
            month_index += 12
            year -= 1
        start = date(year, month_index, 1)
        end = date(year + (month_index == 12), 1 if month_index == 12 else month_index + 1, 1)
        months.append((start.strftime("%b"), applications.filter(applied_date__gte=start, applied_date__lt=end).count()))
    interview_counts = Interview.objects.filter(user=request.user).values("status").annotate(total=Count("id"))
    return render(
        request,
        "reports/reports.html",
        {
            "total_count": applications.count(),
            "counts": counts,
            "month_labels": json.dumps([item[0] for item in months]),
            "month_values": json.dumps([item[1] for item in months]),
            "status_labels": json.dumps([label for _, label in Application.Status.choices]),
            "status_values": json.dumps([counts[key] for key, _ in Application.Status.choices]),
            "interview_counts": interview_counts,
            "interview_total": Interview.objects.filter(user=request.user).count(),
        },
    )


@login_required
def export_applications(request):
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="applications.csv"'
    writer = csv.writer(response)
    writer.writerow(["Company", "Job title", "Location", "Job type", "Applied date", "Status", "Salary"])
    for application in Application.objects.filter(user=request.user):
        writer.writerow(
            [
                application.company_name,
                application.job_title,
                application.location,
                application.get_job_type_display(),
                application.applied_date.isoformat(),
                application.get_status_display(),
                application.salary,
            ]
        )
    return response


@login_required
def notification_list(request):
    notifications = Notification.objects.filter(user=request.user).select_related("application")
    return render(
        request,
        "notifications/notification_list.html",
        {
            "notifications": notifications,
            "unread_count": notifications.filter(is_read=False).count(),
        },
    )


@login_required
@require_POST
def mark_notification_read(request, pk):
    notification = get_object_or_404(Notification, pk=pk, user=request.user)
    notification.is_read = True
    notification.save(update_fields=["is_read"])
    return redirect("notification_list")


@login_required
@require_POST
def mark_all_notifications_read(request):
    Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
    messages.success(request, "All notifications marked as read.")
    return redirect("notification_list")


@login_required
def profile(request):
    profile_obj, _ = Profile.objects.get_or_create(user=request.user)
    form = ProfileForm(request.POST or None, instance=profile_obj, user=request.user)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Profile updated.")
        return redirect("profile")
    return render(request, "accounts/profile.html", {"form": form})
