from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("django-admin/", admin.site.urls),
    path("", include("accounts.urls")),
    path("student/", include("students.urls")),
    path("company/", include("companies.urls")),
    path("officer/", include("placement.urls")),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
