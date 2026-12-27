"""Admin / Placement Officer views. Every view needs the ADMIN role."""
import csv
from datetime import datetime, time, timedelta

from django.contrib import messages
from django.db.models import Count, Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from accounts.decorators import admin_required
from accounts.forms import CompanyRegisterForm, StudentRegisterForm
from accounts.models import User
from companies.forms import AdminJobForm, AdminVisitForm, CompanyProfileForm
from companies.models import Company, CompanyVisit, Job
from students.forms import AdminStudentEditForm
from students.models import StudentProfile

from .forms import ApplicationUpdateForm, InterviewForm, NotificationForm
from .models import Application, Interview, Notification, PlacementRecord
from .utils import change_status, eligible_students, notify, notify_eligible_students


# ------------------------------------------------------------ dashboard
@admin_required
def dashboard(request):
    today = timezone.localdate()
    # Use a start/end range instead of "__date" so it also works on MySQL
    # without timezone tables (common in XAMPP).
    start = timezone.make_aware(datetime.combine(today, time.min))
    end = start + timedelta(days=1)
    in_process = (
        StudentProfile.objects.filter(applications__status__in=Application.IN_PROCESS).distinct().count()
    )
    stats = [
        ("Total Companies", Company.objects.count(), "primary"),
        ("Total Job Openings", Job.objects.filter(is_active=True).count(), "success"),
        ("Total Students", StudentProfile.objects.count(), "info"),
        ("Students in Process", in_process, "warning"),
        ("Placed Students", StudentProfile.objects.filter(is_placed=True).count(), "success"),
        ("Today's Job Openings", Job.objects.filter(created_at__gte=start, created_at__lt=end).count(), "secondary"),
        ("Today's Registrations", User.objects.filter(date_joined__gte=start, date_joined__lt=end).exclude(role="ADMIN").count(), "dark"),
    ]
    pending = User.objects.filter(is_approved=False).exclude(role="ADMIN").count()
    return render(request, "placement/dashboard.html", {"stats": stats, "pending": pending})


# ------------------------------------------------------------ approvals
@admin_required
def pending_registrations(request):
    users = User.objects.filter(is_approved=False).exclude(role="ADMIN").order_by("-date_joined")
    return render(request, "placement/pending.html", {"users": users})


@admin_required
def approve_user(request, pk):
    if request.method == "POST":
        user = get_object_or_404(User, pk=pk)
        user.is_approved = True
        user.save()
        if user.role == User.STUDENT:
            StudentProfile.objects.filter(user=user, status=StudentProfile.REGISTERED).update(status=StudentProfile.APPROVED)
        notify(user, "Your registration has been approved. Welcome!")
        messages.success(request, f"{user.username} approved.")
    return redirect("placement:pending")


@admin_required
def reject_user(request, pk):
    if request.method == "POST":
        user = get_object_or_404(User, pk=pk, is_approved=False)
        name = user.username
        user.delete()
        messages.warning(request, f"Registration of {name} rejected and removed.")
    return redirect("placement:pending")


# ------------------------------------------------------------ students
@admin_required
def student_list(request):
    students = StudentProfile.objects.select_related("user")
    q = request.GET.get("q", "").strip()
    domain = request.GET.get("domain", "").strip()
    year = request.GET.get("year", "").strip()
    status = request.GET.get("status", "").strip()
    if q:
        students = students.filter(Q(user__username__icontains=q) | Q(user__first_name__icontains=q) | Q(skills__icontains=q))
    if domain:
        students = students.filter(domain__icontains=domain)
    if year.isdigit():
        students = students.filter(passout_year=int(year))
    if status:
        students = students.filter(status=status)
    return render(request, "placement/student_list.html", {
        "students": students, "q": q, "domain": domain, "year": year, "status": status,
        "status_choices": StudentProfile.STATUS_CHOICES,
    })


@admin_required
def student_detail(request, pk):
    student = get_object_or_404(StudentProfile, pk=pk)
    return render(request, "placement/student_detail.html", {"s": student})


@admin_required
def student_register(request):
    """Admin registers a student directly (already approved)."""
    form = StudentRegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save(approved=True)
        messages.success(request, "Student registered and approved.")
        return redirect("placement:student_list")
    return render(request, "form.html", {"form": form, "title": "Register Student"})


@admin_required
def student_edit(request, pk):
    student = get_object_or_404(StudentProfile, pk=pk)
    form = AdminStudentEditForm(request.POST or None, instance=student)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Student updated.")
        return redirect("placement:student_list")
    return render(request, "form.html", {"form": form, "title": f"Edit {student}"})


@admin_required
def student_delete(request, pk):
    if request.method == "POST":
        student = get_object_or_404(StudentProfile, pk=pk)
        student.user.delete()
        messages.warning(request, "Student deleted.")
    return redirect("placement:student_list")


# ------------------------------------------------------------ companies
@admin_required
def company_list(request):
    companies = Company.objects.annotate(job_count=Count("jobs"))
    return render(request, "placement/company_list.html", {"companies": companies})


@admin_required
def company_add(request):
    form = CompanyProfileForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Company added.")
        return redirect("placement:company_list")
    return render(request, "form.html", {"form": form, "title": "Add Company"})


@admin_required
def company_register(request):
    """Create a company WITH a login account."""
    form = CompanyRegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save(approved=True)
        messages.success(request, "Company account created and approved.")
        return redirect("placement:company_list")
    return render(request, "form.html", {"form": form, "title": "Register Company with Login"})


@admin_required
def company_edit(request, pk):
    company = get_object_or_404(Company, pk=pk)
    form = CompanyProfileForm(request.POST or None, instance=company)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Company updated.")
        return redirect("placement:company_list")
    return render(request, "form.html", {"form": form, "title": f"Edit {company.name}"})


@admin_required
def company_delete(request, pk):
    if request.method == "POST":
        company = get_object_or_404(Company, pk=pk)
        if company.user:
            company.user.delete()
        else:
            company.delete()
        messages.warning(request, "Company deleted.")
    return redirect("placement:company_list")


# ------------------------------------------------------------ jobs
@admin_required
def job_list(request):
    jobs = Job.objects.select_related("company").annotate(app_count=Count("applications"))
    domain = request.GET.get("domain", "").strip()
    location = request.GET.get("location", "").strip()
    package = request.GET.get("package", "").strip()
    if domain:
        jobs = jobs.filter(domain__icontains=domain)
    if location:
        jobs = jobs.filter(location__icontains=location)
    try:
        if package:
            jobs = jobs.filter(package__gte=float(package))
    except ValueError:
        messages.error(request, "Package must be a number.")
    return render(request, "placement/job_list.html", {"jobs": jobs, "domain": domain, "location": location, "package": package})


@admin_required
def job_add(request):
    form = AdminJobForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        job = form.save()
        count = notify_eligible_students(job)
        messages.success(request, f"Job posted. {count} eligible students notified.")
        return redirect("placement:job_list")
    return render(request, "form.html", {"form": form, "title": "Add Job Requirement"})


@admin_required
def job_edit(request, pk):
    job = get_object_or_404(Job, pk=pk)
    form = AdminJobForm(request.POST or None, instance=job)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Job updated.")
        return redirect("placement:job_list")
    return render(request, "form.html", {"form": form, "title": f"Edit {job}"})


@admin_required
def job_delete(request, pk):
    if request.method == "POST":
        get_object_or_404(Job, pk=pk).delete()
        messages.warning(request, "Job deleted.")
    return redirect("placement:job_list")


@admin_required
def job_eligible(request, pk):
    """Filter eligible students for a job (+ optional extra filters)."""
    job = get_object_or_404(Job, pk=pk)
    students = eligible_students(job)
    domain = request.GET.get("domain", "").strip()
    year = request.GET.get("year", "").strip()
    if domain:
        students = students.filter(domain__icontains=domain)
    if year.isdigit():
        students = students.filter(passout_year=int(year))
    return render(request, "placement/eligible.html", {"job": job, "students": students, "domain": domain, "year": year})


@admin_required
def job_notify(request, pk):
    if request.method == "POST":
        job = get_object_or_404(Job, pk=pk)
        count = notify_eligible_students(job)
        messages.success(request, f"{count} eligible students notified.")
    return redirect("placement:job_list")


# ------------------------------------------------------------ applications
@admin_required
def application_list(request):
    apps = Application.objects.select_related("student__user", "job__company")
    status = request.GET.get("status", "").strip()
    company = request.GET.get("company", "").strip()
    if status:
        apps = apps.filter(status=status)
    if company.isdigit():
        apps = apps.filter(job__company_id=int(company))
    return render(request, "placement/application_list.html", {
        "apps": apps, "status": status, "company": company,
        "status_choices": Application.STATUS_CHOICES, "companies": Company.objects.all(),
    })


@admin_required
def application_update(request, pk):
    app = get_object_or_404(Application, pk=pk)
    form = ApplicationUpdateForm(request.POST or None, instance=app)
    if request.method == "POST" and form.is_valid():
        change_status(app, form.cleaned_data["status"], form.cleaned_data["comments"])
        messages.success(request, "Application status updated.")
        return redirect("placement:application_list")
    return render(request, "form.html", {"form": form, "title": f"Update: {app.student} - {app.job.position}"})


# ------------------------------------------------------------ interviews
@admin_required
def interview_list(request):
    interviews = Interview.objects.select_related("application__student__user", "application__job__company")
    return render(request, "placement/interview_list.html", {"interviews": interviews})


@admin_required
def interview_add(request, app_id):
    app = get_object_or_404(Application, pk=app_id)
    form = InterviewForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        interview = form.save(commit=False)
        interview.application = app
        interview.save()
        change_status(app, Application.INTERVIEW)
        notify(app.student.user,
               f"Interview for {app.job.position} at {app.job.company.name} on {interview.date} at {interview.time}, {interview.location}.")
        messages.success(request, "Interview scheduled and student notified.")
        return redirect("placement:interview_list")
    return render(request, "form.html", {"form": form, "title": f"Schedule Interview: {app.student} - {app.job.position}"})


@admin_required
def interview_edit(request, pk):
    interview = get_object_or_404(Interview, pk=pk)
    form = InterviewForm(request.POST or None, instance=interview)
    if request.method == "POST" and form.is_valid():
        form.save()
        notify(interview.application.student.user, f"Your interview schedule was updated: {interview.date} {interview.time}, {interview.location}.")
        messages.success(request, "Interview updated.")
        return redirect("placement:interview_list")
    return render(request, "form.html", {"form": form, "title": "Edit Interview"})


@admin_required
def interview_delete(request, pk):
    if request.method == "POST":
        get_object_or_404(Interview, pk=pk).delete()
        messages.warning(request, "Interview deleted.")
    return redirect("placement:interview_list")


# ------------------------------------------------------------ visits & history
@admin_required
def visit_list(request):
    return render(request, "placement/visit_list.html", {"visits": CompanyVisit.objects.select_related("company")})


@admin_required
def visit_add(request):
    form = AdminVisitForm(request.POST or None, request.FILES or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Company visit recorded.")
        return redirect("placement:visit_list")
    return render(request, "form.html", {"form": form, "title": "Add Company Visit", "multipart": True})


@admin_required
def hiring_history(request):
    records = PlacementRecord.objects.select_related("student__user", "company")
    return render(request, "placement/history.html", {"records": records})


# ------------------------------------------------------------ notifications
@admin_required
def send_notification(request):
    form = NotificationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        d = form.cleaned_data
        if d["audience"] == "job":
            targets = eligible_students(d["job"])
        elif d["audience"] == "domain":
            targets = StudentProfile.objects.filter(user__is_approved=True, domain__icontains=d["domain"])
        else:
            targets = StudentProfile.objects.filter(user__is_approved=True)
        for s in targets:
            notify(s.user, d["message"])
        messages.success(request, f"Notification sent to {targets.count()} students.")
        return redirect("placement:dashboard")
    return render(request, "form.html", {"form": form, "title": "Send Notification"})


# ------------------------------------------------------------ reports
@admin_required
def reports(request):
    year = request.GET.get("year", "").strip()
    records = PlacementRecord.objects.select_related("student__user", "company")
    students = StudentProfile.objects.all()
    if year.isdigit():
        records = records.filter(student__passout_year=int(year))
        students = students.filter(passout_year=int(year))
    total = students.count()
    placed = students.filter(is_placed=True).count()
    percent = round(placed * 100 / total, 1) if total else 0
    by_company = records.values("company__name").annotate(n=Count("id")).order_by("-n")
    by_status = Application.objects.values("status").annotate(n=Count("id"))

    if request.GET.get("export") == "csv":
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = 'attachment; filename="placement_report.csv"'
        w = csv.writer(response)
        w.writerow(["Student", "Passout Year", "Domain", "Company", "Position", "Package (LPA)", "Placed On"])
        for r in records:
            w.writerow([r.student, r.student.passout_year, r.student.domain, r.company.name, r.position, r.package, r.placed_on])
        return response

    return render(request, "placement/reports.html", {
        "total": total, "placed": placed, "percent": percent, "year": year,
        "by_company": by_company, "by_status": by_status, "records": records,
    })
