from django import forms

from accounts.forms import BootstrapMixin, clean_phone_value

from .models import StudentProfile


class StudentProfileForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = StudentProfile
        fields = [
            "phone", "address", "qualification", "percentage", "passout_year", "domain",
            "skills", "experience", "hobbies", "certifications", "projects",
            "linkedin", "github", "portfolio", "photo", "resume",
        ]
        widgets = {
            "address": forms.Textarea(attrs={"rows": 2}),
            "hobbies": forms.Textarea(attrs={"rows": 2}),
            "certifications": forms.Textarea(attrs={"rows": 3}),
            "projects": forms.Textarea(attrs={"rows": 3}),
            "skills": forms.Textarea(attrs={"rows": 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_bootstrap()

    def clean_phone(self):
        return clean_phone_value(self.cleaned_data["phone"])

    def clean_percentage(self):
        value = self.cleaned_data["percentage"]
        if value < 0 or value > 100:
            raise forms.ValidationError("Percentage must be between 0 and 100.")
        return value

    def clean_linkedin(self):
        url = self.cleaned_data["linkedin"]
        if url and "linkedin.com" not in url:
            raise forms.ValidationError("Enter a valid LinkedIn URL.")
        return url

    def clean_github(self):
        url = self.cleaned_data["github"]
        if url and "github.com" not in url:
            raise forms.ValidationError("Enter a valid GitHub URL.")
        return url


class AdminStudentEditForm(StudentProfileForm):
    """Same as above but without file fields (used by admin to fix small details)."""

    class Meta(StudentProfileForm.Meta):
        fields = ["phone", "qualification", "percentage", "passout_year", "domain", "skills"]
