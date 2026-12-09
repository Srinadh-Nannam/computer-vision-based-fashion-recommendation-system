from django.urls import path

from . import views

urlpatterns = [
    path("", views.landing, name="landing"),
    path("accounts/login/", views.RememberMeLoginView.as_view(), name="login"),
    path("register/", views.register, name="register"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("applications/", views.application_list, name="application_list"),
    path("applications/add/", views.application_create, name="application_create"),
    path("applications/<int:pk>/", views.application_detail, name="application_detail"),
    path("applications/<int:pk>/edit/", views.application_update, name="application_update"),
    path("applications/<int:pk>/delete/", views.application_delete, name="application_delete"),
    path("interviews/", views.interview_list, name="interview_list"),
    path("interviews/add/", views.interview_create, name="interview_create"),
    path("reports/", views.reports, name="reports"),
    path("reports/export/", views.export_applications, name="export_applications"),
    path("notifications/", views.notification_list, name="notification_list"),
    path("notifications/read-all/", views.mark_all_notifications_read, name="mark_all_notifications_read"),
    path("notifications/<int:pk>/read/", views.mark_notification_read, name="mark_notification_read"),
    path("profile/", views.profile, name="profile"),
]
