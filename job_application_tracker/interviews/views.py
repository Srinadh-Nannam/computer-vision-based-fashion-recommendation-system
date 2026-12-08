from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from applications.models import JobApplication
from interviews.forms import InterviewForm
from interviews.models import Interview
from notifications.services import sync_interview_notification


@login_required
def interview_create(request, application_id):
    application = get_object_or_404(JobApplication, pk=application_id, user=request.user)
    form = InterviewForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        interview = form.save(commit=False)
        interview.application = application
        interview.save()
        sync_interview_notification(interview)
        messages.success(request, "Interview scheduled.")
        return redirect("application_detail", pk=application.pk)
    return render(request, "interviews/interview_form.html", {
        "form": form, "application": application, "title": "Schedule interview",
    })


@login_required
def interview_update(request, pk):
    interview = get_object_or_404(Interview, pk=pk, application__user=request.user)
    form = InterviewForm(request.POST or None, instance=interview)
    if request.method == "POST" and form.is_valid():
        interview = form.save()
        sync_interview_notification(interview)
        messages.success(request, "Interview updated.")
        return redirect("application_detail", pk=interview.application_id)
    return render(request, "interviews/interview_form.html", {
        "form": form, "application": interview.application, "title": "Edit interview",
    })


@login_required
def interview_delete(request, pk):
    interview = get_object_or_404(Interview, pk=pk, application__user=request.user)
    application_id = interview.application_id
    if request.method == "POST":
        interview.delete()
        messages.success(request, "Interview deleted.")
        return redirect("application_detail", pk=application_id)
    return render(request, "interviews/interview_confirm_delete.html", {"interview": interview})
