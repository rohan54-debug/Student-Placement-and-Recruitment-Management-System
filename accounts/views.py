from django.contrib import messages
from django.contrib.auth.views import LoginView, PasswordChangeView
from django.shortcuts import redirect, render
from django.urls import reverse_lazy

from .forms import (CompanyLoginForm, CompanyRegisterForm, LoginForm, StudentRegisterForm,
                    StyledPasswordChangeForm)


def home(request):
    if request.user.is_authenticated:
        return redirect("accounts:dashboard_redirect")
    return render(request, "accounts/home.html")


class UserLoginView(LoginView):
    template_name = "accounts/login.html"
    authentication_form = LoginForm
    redirect_authenticated_user = True


class CompanyLoginView(LoginView):
    """Separate login page for companies (same session system, role is checked)."""
    template_name = "accounts/company_login.html"
    authentication_form = CompanyLoginForm
    redirect_authenticated_user = True


class ChangePasswordView(PasswordChangeView):
    """Logged-in users (any role) can change their password."""
    template_name = "form.html"
    form_class = StyledPasswordChangeForm
    success_url = reverse_lazy("accounts:dashboard_redirect")
    extra_context = {"title": "Change Password"}

    def form_valid(self, form):
        messages.success(self.request, "Password changed successfully.")
        return super().form_valid(form)


def dashboard_redirect(request):
    """After login, send each role to its own dashboard."""
    user = request.user
    if not user.is_authenticated:
        return redirect("accounts:login")
    if user.role == "ADMIN":
        return redirect("placement:dashboard")
    if user.role == "COMPANY":
        return redirect("companies:dashboard")
    return redirect("students:dashboard")


def student_register(request):
    form = StudentRegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Registration successful! Please wait for admin approval, then log in.")
        return redirect("accounts:login")
    return render(request, "accounts/register.html", {"form": form, "title": "Student Registration"})


def company_register(request):
    form = CompanyRegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Company registered! Please wait for admin approval, then log in.")
        return redirect("accounts:login")
    return render(request, "accounts/register.html", {"form": form, "title": "Company Registration"})
