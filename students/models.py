from django.conf import settings
from django.db import models

from accounts.validators import validate_image, validate_pdf


class StudentProfile(models.Model):
    """Extra information about a student. One profile per student user."""

    REGISTERED = "Registered"
    APPROVED = "Approved"
    OPTED_OUT = "Opted Out"
    STATUS_CHOICES = [(REGISTERED, "Registered"), (APPROVED, "Approved"), (OPTED_OUT, "Opted Out")]

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="student_profile")
    phone = models.CharField(max_length=15, blank=True)
    address = models.TextField(blank=True)
    qualification = models.CharField(max_length=150, blank=True, help_text="e.g. B.Tech CSE")
    percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0, help_text="Overall % or CGPA x 9.5")
    passout_year = models.PositiveIntegerField(null=True, blank=True)
    domain = models.CharField(max_length=100, blank=True)
    skills = models.TextField(blank=True, help_text="Comma separated. e.g. Python, Django, SQL")
    experience = models.CharField(max_length=200, blank=True, help_text="e.g. Fresher or 6 months internship")
    hobbies = models.TextField(blank=True)
    certifications = models.TextField(blank=True)
    projects = models.TextField(blank=True)
    linkedin = models.URLField(blank=True)
    github = models.URLField(blank=True)
    portfolio = models.URLField(blank=True)
    photo = models.ImageField(upload_to="photos/", blank=True, validators=[validate_image])
    resume = models.FileField(upload_to="resumes/", blank=True, validators=[validate_pdf])
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=REGISTERED)
    is_placed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    @property
    def skill_list(self):
        return [s.strip().lower() for s in self.skills.split(",") if s.strip()]

    def __str__(self):
        return self.user.get_full_name() or self.user.username
