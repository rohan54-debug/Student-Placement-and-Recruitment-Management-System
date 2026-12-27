"""Helper functions used by student, company and admin views."""
from students.models import StudentProfile

from .models import Application, Notification, PlacementRecord


def eligible_students(job):
    """Return approved students who match the job's eligibility criteria."""
    qs = StudentProfile.objects.filter(
        user__is_approved=True,
        status=StudentProfile.APPROVED,
        is_placed=False,
        percentage__gte=job.min_percentage,
    )
    if job.domain:
        qs = qs.filter(domain__iexact=job.domain)
    if job.eligible_passout_year:
        qs = qs.filter(passout_year=job.eligible_passout_year)
    return qs.select_related("user")


def is_eligible(student, job):
    return eligible_students(job).filter(pk=student.pk).exists()


def notify(user, message):
    Notification.objects.create(user=user, message=message[:300])


def notify_eligible_students(job):
    """Workflow step 4: eligible students receive a job notification."""
    count = 0
    for student in eligible_students(job):
        notify(student.user, f"New job: {job.position} at {job.company.name} ({job.package} LPA). Apply now!")
        count += 1
    return count


def change_status(application, status, comments=None):
    """Update application status, notify the student, and keep placement history."""
    old = application.status
    application.status = status
    if comments is not None:
        application.comments = comments
    application.save()
    student = application.student
    job = application.job

    if status == Application.SELECTED:
        PlacementRecord.objects.get_or_create(
            student=student, job=job,
            defaults={"company": job.company, "package": job.package, "position": job.position},
        )
        student.is_placed = True
        student.save(update_fields=["is_placed"])
    elif old == Application.SELECTED:
        # status moved away from Selected -> undo placement
        PlacementRecord.objects.filter(student=student, job=job).delete()
        if not student.placements.exists():
            student.is_placed = False
            student.save(update_fields=["is_placed"])

    if old != status:
        notify(student.user, f"Your application for {job.position} at {job.company.name} is now: {status}.")
