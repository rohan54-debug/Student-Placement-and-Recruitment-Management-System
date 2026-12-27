"""Role-based access control: decorators that protect views."""
from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect


def role_required(role):
    def decorator(view_func):
        @wraps(view_func)
        @login_required
        def wrapper(request, *args, **kwargs):
            if request.user.role != role:
                messages.error(request, "You do not have permission to open that page.")
                return redirect("accounts:dashboard_redirect")
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator


admin_required = role_required("ADMIN")
student_required = role_required("STUDENT")
company_required = role_required("COMPANY")
