from django.conf import settings
from django.db import models
from django.utils import timezone

from accounts.validators import validate_image


class Company(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="company", null=True, blank=True)
    name = models.CharField(max_length=150, unique=True)
    location = models.CharField(max_length=150)
    domain = models.CharField(max_length=100)
    head_office = models.CharField(max_length=150, blank=True)
    phone = models.CharField(max_length=15, blank=True)
    branches = models.TextField(blank=True)
    email = models.EmailField(blank=True)
    linkedin = models.URLField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "companies"

    @property
    def company_id(self):
        """Readable company ID such as CMP0007."""
        return f"CMP{self.pk:04d}"

    def __str__(self):
        return self.name


class Job(models.Model):
    FULL_TIME = "Full Time"
    PART_TIME = "Part Time"
    INTERNSHIP = "Internship"
    CONTRACT = "Contract"
    CONTRACT_CHOICES = [(c, c) for c in (FULL_TIME, PART_TIME, INTERNSHIP, CONTRACT)]

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name="jobs")
    position = models.CharField(max_length=150)
    domain = models.CharField(max_length=100)
    qualification = models.CharField(max_length=150)
    package = models.DecimalField(max_digits=6, decimal_places=2, help_text="Package in LPA (lakhs per annum)")
    location = models.CharField(max_length=150)
    contract_type = models.CharField(max_length=20, choices=CONTRACT_CHOICES, default=FULL_TIME)
    required_skills = models.TextField(help_text="Comma separated")
    experience = models.CharField(max_length=100, default="Fresher")
    description = models.TextField(blank=True)
    # ----- eligibility criteria -----
    min_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    eligible_passout_year = models.PositiveIntegerField(null=True, blank=True, help_text="Leave empty for all years")
    last_date = models.DateField(null=True, blank=True, help_text="Last date to apply")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    @property
    def is_open(self):
        if not self.is_active:
            return False
        return self.last_date is None or self.last_date >= timezone.localdate()

    def __str__(self):
        return f"{self.position} - {self.company.name}"


class CompanyVisit(models.Model):
    """Record of a company visiting the campus."""

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name="visits")
    visit_date = models.DateField()
    purpose = models.CharField(max_length=200)
    notes = models.TextField(blank=True)
    photo = models.ImageField(upload_to="visits/", blank=True, validators=[validate_image])

    class Meta:
        ordering = ["-visit_date"]

    def __str__(self):
        return f"{self.company.name} visit on {self.visit_date}"
