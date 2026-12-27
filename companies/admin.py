from django.contrib import admin

from .models import Company, CompanyVisit, Job

admin.site.register(Company)
admin.site.register(Job)
admin.site.register(CompanyVisit)
