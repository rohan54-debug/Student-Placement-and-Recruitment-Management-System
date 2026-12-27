from django.contrib import admin

from .models import StudentProfile


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "domain", "passout_year", "status", "is_placed")
    list_filter = ("status", "is_placed", "passout_year")
    search_fields = ("user__username", "user__first_name", "skills")
