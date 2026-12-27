import re

from django import forms
from django.contrib.auth.forms import AuthenticationForm, PasswordChangeForm, UserCreationForm

from companies.models import Company
from students.models import StudentProfile

from .models import User

phone_regex = re.compile(r"^\+?\d{10,13}$")


def clean_phone_value(value):
    if value and not phone_regex.match(value):
        raise forms.ValidationError("Enter a valid phone number (10 to 13 digits).")
    return value


class BootstrapMixin:
    """Adds Bootstrap CSS class to every field."""

    def apply_bootstrap(self):
        for field in self.fields.values():
            css = "form-check-input" if isinstance(field.widget, forms.CheckboxInput) else "form-control"
            field.widget.attrs["class"] = css


class LoginForm(BootstrapMixin, AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_bootstrap()

    def confirm_login_allowed(self, user):
        super().confirm_login_allowed(user)
        if user.role != User.ADMIN and not user.is_approved:
            raise forms.ValidationError(
                "Your account is waiting for admin approval. Please try again later.",
                code="not_approved",
            )


class CompanyLoginForm(LoginForm):
    """Login form used only on the company login page.
    - accepts company e-mail OR username
    - refuses students and admins (they use the main login page)"""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].label = "Company Email / Username"
        self.fields["username"].widget.attrs["placeholder"] = "hr@company.com or username"

    def clean(self):
        identifier = (self.cleaned_data.get("username") or "").strip()
        if "@" in identifier:
            match = User.objects.filter(email__iexact=identifier, role=User.COMPANY).first()
            if match:
                self.cleaned_data["username"] = match.username
        return super().clean()

    def confirm_login_allowed(self, user):
        if user.role != User.COMPANY:
            raise forms.ValidationError(
                "This page is only for companies. Students and the placement officer must use the main Login page.",
                code="wrong_role",
            )
        super().confirm_login_allowed(user)


class StyledPasswordChangeForm(BootstrapMixin, PasswordChangeForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_bootstrap()


class StudentRegisterForm(BootstrapMixin, UserCreationForm):
    first_name = forms.CharField(max_length=50, required=True)
    last_name = forms.CharField(max_length=50, required=True)
    email = forms.EmailField(required=True)
    phone = forms.CharField(max_length=15, required=True)
    passout_year = forms.IntegerField(min_value=2000, max_value=2100, label="Passout year")
    domain = forms.CharField(max_length=100, label="Domain (e.g. Python, Data Science)")

    class Meta:
        model = User
        fields = ("username", "first_name", "last_name", "email", "phone")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_bootstrap()

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("This email is already registered.")
        return email

    def clean_phone(self):
        return clean_phone_value(self.cleaned_data["phone"])

    def save(self, commit=True, approved=False):
        user = super().save(commit=False)
        user.role = User.STUDENT
        user.is_approved = approved
        user.email = self.cleaned_data["email"]
        user.phone = self.cleaned_data["phone"]
        if commit:
            user.save()
            StudentProfile.objects.create(
                user=user,
                phone=user.phone,
                passout_year=self.cleaned_data["passout_year"],
                domain=self.cleaned_data["domain"],
                status=StudentProfile.APPROVED if approved else StudentProfile.REGISTERED,
            )
        return user


class CompanyRegisterForm(BootstrapMixin, UserCreationForm):
    email = forms.EmailField(required=True)
    company_name = forms.CharField(max_length=150)
    location = forms.CharField(max_length=150)
    domain = forms.CharField(max_length=100)
    phone = forms.CharField(max_length=15)

    class Meta:
        model = User
        fields = ("username", "email", "phone")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_bootstrap()

    def clean_email(self):
        email = self.cleaned_data["email"].lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("This email is already registered.")
        return email

    def clean_phone(self):
        return clean_phone_value(self.cleaned_data["phone"])

    def clean_company_name(self):
        name = self.cleaned_data["company_name"].strip()
        if Company.objects.filter(name__iexact=name).exists():
            raise forms.ValidationError("A company with this name already exists.")
        return name

    def save(self, commit=True, approved=False):
        user = super().save(commit=False)
        user.role = User.COMPANY
        user.is_approved = approved
        user.email = self.cleaned_data["email"]
        user.phone = self.cleaned_data["phone"]
        if commit:
            user.save()
            Company.objects.create(
                user=user,
                name=self.cleaned_data["company_name"],
                location=self.cleaned_data["location"],
                domain=self.cleaned_data["domain"],
                phone=self.cleaned_data["phone"],
                email=user.email,
            )
        return user
