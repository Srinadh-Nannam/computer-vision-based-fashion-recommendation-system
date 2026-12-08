import csv
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Count
from django.db.models.functions import TruncMonth
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.core.paginator import Paginator

from applications.forms import JobApplicationForm
from applications.models import JobApplication
from interviews.models import Interview
from notifications.services import sync_follow_up_notification


@login_required
def dashboard(request):
    user_apps = JobApplication.objects.filter(user=request.user)
    counts = {status: user_apps.filter(status=status).count() for status, _ in JobApplication.Status.choices}
    status_stats = [
        {"label": label, "count": counts[value]}
        for value, label in JobApplication.Status.choices
    ]
    monthly = (
        user_apps.annotate(month=TruncMonth("applied_date"))
        .values("month")
        .annotate(total=Count("id"))
        .order_by("-month")[:12]
    )
    upcoming_interviews = Interview.objects.filter(
        application__user=request.user,
        scheduled_date__gte=timezone.localdate(),
        status=Interview.Status.SCHEDULED,
    ).select_related("application").order_by("scheduled_date", "scheduled_time")[:5]
    return render(request, "applications/dashboard.html", {
        "total": user_apps.count(),
        "status_stats": status_stats,
        "recent_applications": user_apps[:5],
        "monthly_stats": monthly,
        "upcoming_interviews": upcoming_interviews,
    })


@login_required
def application_list(request):
    queryset = JobApplication.objects.filter(user=request.user)
    query = request.GET.get("q", "").strip()
    if query:
        from django.db.models import Q
        queryset = queryset.filter(
            Q(company_name__icontains=query) | Q(job_title__icontains=query) | Q(location__icontains=query)
        )
    status = request.GET.get("status", "")
    job_type = request.GET.get("job_type", "")
    if status in JobApplication.Status.values:
        queryset = queryset.filter(status=status)
    if job_type in JobApplication.JobType.values:
        queryset = queryset.filter(job_type=job_type)
    sort = request.GET.get("sort", "-applied_date")
    allowed_sorts = {"applied_date", "-applied_date", "company_name", "-company_name"}
    queryset = queryset.order_by(sort if sort in allowed_sorts else "-applied_date")
    page_obj = Paginator(queryset, 10).get_page(request.GET.get("page"))
    return render(request, "applications/application_list.html", {
        "page_obj": page_obj,
        "statuses": JobApplication.Status.choices,
        "job_types": JobApplication.JobType.choices,
        "filters": {"q": query, "status": status, "job_type": job_type, "sort": sort},
    })


@login_required
def application_detail(request, pk):
    application = get_object_or_404(
        JobApplication.objects.prefetch_related("interviews"),
        pk=pk, user=request.user,
    )
    return render(request, "applications/application_detail.html", {"application": application})


@login_required
def application_create(request):
    form = JobApplicationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        application = form.save(commit=False)
        application.user = request.user
        application.save()
        sync_follow_up_notification(application)
        messages.success(request, "Application added.")
        return redirect(application)
    return render(request, "applications/application_form.html", {"form": form, "title": "Add application"})


@login_required
def application_update(request, pk):
    application = get_object_or_404(JobApplication, pk=pk, user=request.user)
    form = JobApplicationForm(request.POST or None, instance=application)
    if request.method == "POST" and form.is_valid():
        application = form.save()
        sync_follow_up_notification(application)
        messages.success(request, "Application updated.")
        return redirect(application)
    return render(request, "applications/application_form.html", {"form": form, "title": "Edit application"})


@login_required
def application_delete(request, pk):
    application = get_object_or_404(JobApplication, pk=pk, user=request.user)
    if request.method == "POST":
        application.delete()
        messages.success(request, "Application deleted.")
        return redirect("application_list")
    return render(request, "applications/application_confirm_delete.html", {"application": application})


@login_required
def export_applications_csv(request):
    applications = JobApplication.objects.filter(user=request.user).order_by("-applied_date")
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="job_applications.csv"'
    writer = csv.writer(response)
    writer.writerow(["Company", "Job title", "Location", "Type", "Work mode", "Salary", "Applied date", "Status", "URL", "Notes"])
    for application in applications:
        writer.writerow([
            application.company_name, application.job_title, application.location,
            application.get_job_type_display(), application.get_work_mode_display(),
            application.salary or "", application.applied_date, application.get_status_display(),
            application.application_url, application.notes,
        ])
    return response
