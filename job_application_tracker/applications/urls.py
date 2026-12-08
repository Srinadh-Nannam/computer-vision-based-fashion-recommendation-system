from django.urls import path
from applications import views

urlpatterns = [
    path("", views.application_list, name="application_list"),
    path("add/", views.application_create, name="application_create"),
    path("export/csv/", views.export_applications_csv, name="export_applications_csv"),
    path("<int:pk>/", views.application_detail, name="application_detail"),
    path("<int:pk>/edit/", views.application_update, name="application_update"),
    path("<int:pk>/delete/", views.application_delete, name="application_delete"),
]
