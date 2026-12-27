"""Company views. Every view needs the COMPANY role."""
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from accounts.decorators import company_required
from placement.forms import ApplicationUpdateForm
from placement.models import Application
from placement.utils import change_status, notify_eligible_students

from .forms import CompanyProfileForm, CompanyVisitForm, JobForm
from .models import CompanyVisit, Job


def _company(request):
    return request.user.company


@company_required
def dashboard(request):
    company = _company(request)
    apps = Application.objects.filter(job__company=company)
    context = {
        "company": company,
        "job_count": company.jobs.count(),
        "app_count": apps.count(),
        "shortlisted": apps.filter(status=Application.SHORTLISTED).count(),
        "selected": apps.filter(status=Application.SELECTED).count(),
        "recent": apps.select_related("student__user", "job")[:5],
    }
    return render(request, "companies/dashboard.html", context)


@company_required
def profile(request):
    company = _company(request)
    form = CompanyProfileForm(request.POST or None, instance=company)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Company profile updated.")
        return redirect("companies:dashboard")
    return render(request, "form.html", {"form": form, "title": "Company Profile"})


@company_required
def job_list(request):
    jobs = _company(request).jobs.all()
    return render(request, "companies/jobs.html", {"jobs": jobs})


@company_required
def job_add(request):
    form = JobForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        job = form.save(commit=False)
        job.company = _company(request)
        job.save()
        count = notify_eligible_students(job)
        messages.success(request, f"Job posted. {count} eligible students notified.")
        return redirect("companies:jobs")
    return render(request, "form.html", {"form": form, "title": "Add Job Requirement"})


@company_required
def job_edit(request, pk):
    job = get_object_or_404(Job, pk=pk, company=_company(request))
    form = JobForm(request.POST or None, instance=job)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Job updated.")
        return redirect("companies:jobs")
    return render(request, "form.html", {"form": form, "title": f"Edit {job.position}"})


@company_required
def job_repost(request, pk):
    """Repost a previous job requirement as a new opening (copy)."""
    job = get_object_or_404(Job, pk=pk, company=_company(request))
    form = JobForm(request.POST or None, instance=job)
    if request.method == "POST" and form.is_valid():
        new_job = form.save(commit=False)
        new_job.pk = None          # saving with no pk creates a NEW row
        new_job.company = _company(request)
        new_job.is_active = True
        new_job.save()
        notify_eligible_students(new_job)
        messages.success(request, "Job reposted as a new requirement.")
        return redirect("companies:jobs")
    return render(request, "form.html", {"form": form, "title": f"Repost: {job.position} (change details and save)"})


@company_required
def job_delete(request, pk):
    if request.method == "POST":
        get_object_or_404(Job, pk=pk, company=_company(request)).delete()
        messages.warning(request, "Job deleted.")
    return redirect("companies:jobs")


@company_required
def applications(request):
    apps = Application.objects.filter(job__company=_company(request)).select_related("student__user", "job")
    job_id = request.GET.get("job", "")
    status = request.GET.get("status", "")
    if job_id.isdigit():
        apps = apps.filter(job_id=int(job_id))
    if status:
        apps = apps.filter(status=status)
    return render(request, "companies/applications.html", {
        "apps": apps, "jobs": _company(request).jobs.all(), "job_id": job_id, "status": status,
        "status_choices": Application.STATUS_CHOICES,
    })


@company_required
def application_detail(request, pk):
    app = get_object_or_404(Application, pk=pk, job__company=_company(request))
    return render(request, "companies/application_detail.html", {"app": app, "s": app.student})


@company_required
def application_update(request, pk):
    app = get_object_or_404(Application, pk=pk, job__company=_company(request))
    form = ApplicationUpdateForm(request.POST or None, instance=app)
    # The placement officer schedules interviews, so hide that option here.
    form.fields["status"].choices = [c for c in Application.STATUS_CHOICES if c[0] != Application.INTERVIEW]
    if request.method == "POST" and form.is_valid():
        change_status(app, form.cleaned_data["status"], form.cleaned_data["comments"])
        messages.success(request, "Hiring status updated.")
        return redirect("companies:applications")
    return render(request, "form.html", {"form": form, "title": f"Update: {app.student} - {app.job.position}"})


@company_required
def visits(request):
    form = CompanyVisitForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        visit = form.save(commit=False)
        visit.company = _company(request)
        visit.save()
        messages.success(request, "Visit record saved.")
        return redirect("companies:visits")
    items = CompanyVisit.objects.filter(company=_company(request))
    return render(request, "companies/visits.html", {"form": form, "visits": items})
