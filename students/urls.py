from django.urls import path

from . import views

app_name = "students"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("profile/", views.profile_view, name="profile"),
    path("profile/edit/", views.profile_edit, name="profile_edit"),
    path("jobs/", views.job_list, name="jobs"),
    path("jobs/<int:pk>/", views.job_detail, name="job_detail"),
    path("jobs/<int:pk>/apply/", views.apply_job, name="apply"),
    path("opt-out/", views.opt_out, name="opt_out"),
    path("applications/", views.applications, name="applications"),
    path("interviews/", views.interviews, name="interviews"),
    path("history/", views.history, name="history"),
    path("notifications/", views.notifications, name="notifications"),
]
