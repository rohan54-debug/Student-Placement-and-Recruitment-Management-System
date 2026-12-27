from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """One user table for all three roles. The 'role' field decides what the user can do."""

    ADMIN = "ADMIN"
    STUDENT = "STUDENT"
    COMPANY = "COMPANY"
    ROLE_CHOICES = [
        (ADMIN, "Admin / Placement Officer"),
        (STUDENT, "Student"),
        (COMPANY, "Company"),
    ]

    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default=STUDENT)
    phone = models.CharField(max_length=15, blank=True)
    # Students and companies must be approved by the admin before login.
    is_approved = models.BooleanField(default=False)

    def save(self, *args, **kwargs):
        # Superusers created with "createsuperuser" are automatically Admins.
        if self.is_superuser:
            self.role = self.ADMIN
            self.is_approved = True
        super().save(*args, **kwargs)

    @property
    def is_admin_role(self):
        return self.role == self.ADMIN

    @property
    def is_student_role(self):
        return self.role == self.STUDENT

    @property
    def is_company_role(self):
        return self.role == self.COMPANY

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.role})"
