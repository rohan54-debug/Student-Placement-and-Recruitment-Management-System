from datetime import date

from django import forms

from accounts.forms import BootstrapMixin, clean_phone_value

from .models import Company, CompanyVisit, Job


class CompanyProfileForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Company
        fields = ["name", "location", "domain", "head_office", "phone", "branches", "email", "linkedin"]
        widgets = {"branches": forms.Textarea(attrs={"rows": 2})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_bootstrap()

    def clean_phone(self):
        return clean_phone_value(self.cleaned_data["phone"])


class JobForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Job
        fields = [
            "position", "domain", "qualification", "package", "location", "contract_type",
            "required_skills", "experience", "description",
            "min_percentage", "eligible_passout_year", "last_date", "is_active",
        ]
        widgets = {
            "last_date": forms.DateInput(attrs={"type": "date"}),
            "description": forms.Textarea(attrs={"rows": 3}),
            "required_skills": forms.Textarea(attrs={"rows": 2}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_bootstrap()

    def clean_package(self):
        value = self.cleaned_data["package"]
        if value <= 0:
            raise forms.ValidationError("Package must be greater than zero.")
        return value

    def clean_min_percentage(self):
        value = self.cleaned_data["min_percentage"]
        if value < 0 or value > 100:
            raise forms.ValidationError("Percentage must be between 0 and 100.")
        return value

    def clean_last_date(self):
        value = self.cleaned_data["last_date"]
        if value and value < date.today() and (not self.instance.pk or "last_date" in self.changed_data):
            raise forms.ValidationError("Last date cannot be in the past.")
        return value


class AdminJobForm(JobForm):
    """Admin can post a job on behalf of any company."""

    class Meta(JobForm.Meta):
        fields = ["company"] + JobForm.Meta.fields


class CompanyVisitForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = CompanyVisit
        fields = ["visit_date", "purpose", "notes", "photo"]
        widgets = {"visit_date": forms.DateInput(attrs={"type": "date"}), "notes": forms.Textarea(attrs={"rows": 3})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_bootstrap()


class AdminVisitForm(CompanyVisitForm):
    class Meta(CompanyVisitForm.Meta):
        fields = ["company"] + CompanyVisitForm.Meta.fields
