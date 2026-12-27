from django.urls import path

from . import views

app_name = "placement"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("pending/", views.pending_registrations, name="pending"),
    path("approve/<int:pk>/", views.approve_user, name="approve"),
    path("reject/<int:pk>/", views.reject_user, name="reject"),

    path("students/", views.student_list, name="student_list"),
    path("students/add/", views.student_register, name="student_register"),
    path("students/<int:pk>/", views.student_detail, name="student_detail"),
    path("students/<int:pk>/edit/", views.student_edit, name="student_edit"),
    path("students/<int:pk>/delete/", views.student_delete, name="student_delete"),

    path("companies/", views.company_list, name="company_list"),
    path("companies/add/", views.company_add, name="company_add"),
    path("companies/register/", views.company_register, name="company_register"),
    path("companies/<int:pk>/edit/", views.company_edit, name="company_edit"),
    path("companies/<int:pk>/delete/", views.company_delete, name="company_delete"),

    path("jobs/", views.job_list, name="job_list"),
    path("jobs/add/", views.job_add, name="job_add"),
    path("jobs/<int:pk>/edit/", views.job_edit, name="job_edit"),
    path("jobs/<int:pk>/delete/", views.job_delete, name="job_delete"),
    path("jobs/<int:pk>/eligible/", views.job_eligible, name="job_eligible"),
    path("jobs/<int:pk>/notify/", views.job_notify, name="job_notify"),

    path("applications/", views.application_list, name="application_list"),
    path("applications/<int:pk>/update/", views.application_update, name="application_update"),

    path("interviews/", views.interview_list, name="interview_list"),
    path("interviews/add/<int:app_id>/", views.interview_add, name="interview_add"),
    path("interviews/<int:pk>/edit/", views.interview_edit, name="interview_edit"),
    path("interviews/<int:pk>/delete/", views.interview_delete, name="interview_delete"),

    path("visits/", views.visit_list, name="visit_list"),
    path("visits/add/", views.visit_add, name="visit_add"),
    path("history/", views.hiring_history, name="history"),
    path("notify/", views.send_notification, name="send_notification"),
    path("reports/", views.reports, name="reports"),
]
