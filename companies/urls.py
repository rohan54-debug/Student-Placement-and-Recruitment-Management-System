from django.urls import path

from . import views

app_name = "companies"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("profile/", views.profile, name="profile"),
    path("jobs/", views.job_list, name="jobs"),
    path("jobs/add/", views.job_add, name="job_add"),
    path("jobs/<int:pk>/edit/", views.job_edit, name="job_edit"),
    path("jobs/<int:pk>/repost/", views.job_repost, name="job_repost"),
    path("jobs/<int:pk>/delete/", views.job_delete, name="job_delete"),
    path("applications/", views.applications, name="applications"),
    path("applications/<int:pk>/", views.application_detail, name="application_detail"),
    path("applications/<int:pk>/update/", views.application_update, name="application_update"),
    path("visits/", views.visits, name="visits"),
]
