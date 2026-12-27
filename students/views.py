"""Student views. Every view needs the STUDENT role."""
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from accounts.decorators import student_required
from companies.models import Job
from placement.models import Application, Interview, PlacementRecord
from placement.utils import is_eligible

from .forms import StudentProfileForm
from .models import StudentProfile


def _profile(request):
    return request.user.student_profile


@student_required
def dashboard(request):
    profile = _profile(request)
    apps = profile.applications.all()
    context = {
        "profile": profile,
        "total_apps": apps.count(),
        "in_process": apps.filter(status__in=Application.IN_PROCESS).count(),
        "selected": apps.filter(status=Application.SELECTED).count(),
        "rejected": apps.filter(status=Application.REJECTED).count(),
        "upcoming": Interview.objects.filter(application__student=profile, date__gte=timezone.localdate()).select_related("application__job__company")[:5],
        "notes": request.user.notifications.all()[:5],
    }
    return render(request, "students/dashboard.html", context)


@student_required
def profile_edit(request):
    profile = _profile(request)
    form = StudentProfileForm(request.POST or None, request.FILES or None, instance=profile)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Profile saved.")
        return redirect("students:profile")
    return render(request, "form.html", {"form": form, "title": "Create / Update Profile", "multipart": True})


@student_required
def profile_view(request):
    return render(request, "students/profile.html", {"s": _profile(request)})


@student_required
def job_list(request):
    profile = _profile(request)
    jobs = [j for j in Job.objects.filter(is_active=True).select_related("company") if j.is_open]
    applied_ids = set(profile.applications.values_list("job_id", flat=True))
    rows = []
    for job in jobs:
        rows.append({
            "job": job,
            "applied": job.pk in applied_ids,
            "eligible": is_eligible(profile, job),
        })
    return render(request, "students/jobs.html", {"rows": rows, "profile": profile})


@student_required
def job_detail(request, pk):
    profile = _profile(request)
    job = get_object_or_404(Job, pk=pk)
    return render(request, "students/job_detail.html", {
        "job": job,
        "eligible": is_eligible(profile, job),
        "applied": profile.applications.filter(job=job).exists(),
        "profile": profile,
    })


@student_required
def apply_job(request, pk):
    if request.method != "POST":
        return redirect("students:jobs")
    profile = _profile(request)
    job = get_object_or_404(Job, pk=pk)

    if profile.status == StudentProfile.OPTED_OUT:
        messages.error(request, "You have opted out of placement. Opt in again to apply.")
    elif profile.status != StudentProfile.APPROVED:
        messages.error(request, "Your registration is not approved yet.")
    elif not job.is_open:
        messages.error(request, "This job is closed.")
    elif not profile.resume:
        messages.error(request, "Please upload your resume (PDF) in your profile before applying.")
    elif not is_eligible(profile, job):
        messages.error(request, "You do not meet the eligibility criteria for this job.")
    elif profile.applications.filter(job=job).exists():
        messages.info(request, "You have already applied for this job.")
    else:
        Application.objects.create(student=profile, job=job)
        messages.success(request, f"Applied for {job.position} at {job.company.name}.")
    return redirect("students:applications")


@student_required
def opt_out(request):
    profile = _profile(request)
    if request.method == "POST":
        if profile.status == StudentProfile.OPTED_OUT:
            profile.status = StudentProfile.APPROVED
            messages.success(request, "You have opted back in to placement.")
        else:
            profile.status = StudentProfile.OPTED_OUT
            messages.warning(request, "You have opted out of placement.")
        profile.save(update_fields=["status"])
        return redirect("students:dashboard")
    return render(request, "students/opt_out.html", {"profile": profile})


@student_required
def applications(request):
    apps = _profile(request).applications.select_related("job__company")
    return render(request, "students/applications.html", {"apps": apps})


@student_required
def interviews(request):
    items = Interview.objects.filter(application__student=_profile(request)).select_related("application__job__company")
    return render(request, "students/interviews.html", {"interviews": items})


@student_required
def history(request):
    records = PlacementRecord.objects.filter(student=_profile(request)).select_related("company")
    return render(request, "students/history.html", {"records": records})


@student_required
def notifications(request):
    notes = list(request.user.notifications.all()[:50])
    request.user.notifications.filter(is_read=False).update(is_read=True)
    return render(request, "students/notifications.html", {"notes": notes})
