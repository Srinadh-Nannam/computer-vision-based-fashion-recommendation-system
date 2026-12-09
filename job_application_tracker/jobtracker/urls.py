from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from applications.views import dashboard

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", dashboard, name="dashboard"),
    path("accounts/", include("accounts.urls")),
    path("applications/", include("applications.urls")),
    path("interviews/", include("interviews.urls")),
    path("notifications/", include("notifications.urls")),
    path('testing/', include("testing.urls")),
    path('testing1/', include("testing1.urls"))
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
