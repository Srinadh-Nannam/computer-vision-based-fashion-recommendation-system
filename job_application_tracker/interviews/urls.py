from django.urls import path
from interviews import views

urlpatterns = [
    path("application/<int:application_id>/add/", views.interview_create, name="interview_create"),
    path("<int:pk>/edit/", views.interview_update, name="interview_update"),
    path("<int:pk>/delete/", views.interview_delete, name="interview_delete"),
]
