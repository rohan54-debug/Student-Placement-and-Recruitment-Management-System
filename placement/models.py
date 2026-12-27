from django.conf import settings
from django.db import models

from companies.models import Company, Job
from students.models import StudentProfile


class Application(models.Model):
    """A student's application for a job. The 'status' moves through the workflow."""

    APPLIED = "Applied"
    UNDER_PROCESS = "Under Process"
    SHORTLISTED = "Shortlisted"
    INTERVIEW = "Interview Scheduled"
    SELECTED = "Selected"
    REJECTED = "Rejected"
    STATUS_CHOICES = [(s, s) for s in (APPLIED, UNDER_PROCESS, SHORTLISTED, INTERVIEW, SELECTED, REJECTED)]
    IN_PROCESS = [APPLIED, UNDER_PROCESS, SHORTLISTED, INTERVIEW]

    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name="applications")
    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name="applications")
    status = models.CharField(max_length=25, choices=STATUS_CHOICES, default=APPLIED)
    comments = models.TextField(blank=True, help_text="Notes by company / officer")
    applied_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-applied_at"]
        unique_together = ("student", "job")  # a student cannot apply twice for one job

    def __str__(self):
        return f"{self.student} -> {self.job} [{self.status}]"


class Interview(models.Model):
    application = models.ForeignKey(Application, on_delete=models.CASCADE, related_name="interviews")
    date = models.DateField()
    time = models.TimeField()
    location = models.CharField(max_length=200)
    mode = models.CharField(max_length=20, choices=[("Offline", "Offline"), ("Online", "Online")], default="Offline")
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["date", "time"]

    def __str__(self):
        return f"Interview {self.application} on {self.date}"


class Notification(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notifications")
    message = models.CharField(max_length=300)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"To {self.user}: {self.message[:40]}"


class PlacementRecord(models.Model):
    """Hiring history / placement history. Created when a student is Selected."""

    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name="placements")
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name="hires")
    job = models.ForeignKey(Job, on_delete=models.SET_NULL, null=True)
    package = models.DecimalField(max_digits=6, decimal_places=2)
    position = models.CharField(max_length=150)
    placed_on = models.DateField(auto_now_add=True)

    class Meta:
        ordering = ["-placed_on"]

    def __str__(self):
        return f"{self.student} placed at {self.company}"
