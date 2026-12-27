"""Creates demo data: python manage.py seed_demo"""
from datetime import date, timedelta

from django.core.management.base import BaseCommand

from accounts.models import User
from companies.models import Company, Job
from students.models import StudentProfile


class Command(BaseCommand):
    help = "Create demo admin, company, student and job for testing"

    def handle(self, *args, **options):
        if not User.objects.filter(username="admin").exists():
            User.objects.create_superuser("admin", "admin@college.edu", "Admin@12345")
            self.stdout.write("Admin created: admin / Admin@12345")

        if not User.objects.filter(username="techcorp").exists():
            cu = User.objects.create_user("techcorp", "hr@techcorp.com", "Company@12345",
                                          role=User.COMPANY, is_approved=True, phone="9876543210")
            company = Company.objects.create(user=cu, name="TechCorp Solutions", location="Pune",
                                             domain="Python", head_office="Bengaluru", phone="9876543210",
                                             email="hr@techcorp.com")
            Job.objects.create(company=company, position="Python Developer", domain="Python",
                               qualification="B.Tech / BCA / MCA", package=4.5, location="Pune",
                               required_skills="Python, Django, SQL", experience="Fresher",
                               min_percentage=60, eligible_passout_year=date.today().year,
                               last_date=date.today() + timedelta(days=30))
            self.stdout.write("Company created: techcorp / Company@12345")

        if not User.objects.filter(username="student1").exists():
            su = User.objects.create_user("student1", "student1@college.edu", "Student@12345",
                                          first_name="Asha", last_name="Patil", role=User.STUDENT,
                                          is_approved=True, phone="9123456780")
            StudentProfile.objects.create(user=su, phone="9123456780", qualification="B.Tech CSE",
                                          percentage=75, passout_year=date.today().year, domain="Python",
                                          skills="Python, Django, SQL", status=StudentProfile.APPROVED)
            self.stdout.write("Student created: student1 / Student@12345 (upload a PDF resume before applying)")
        self.stdout.write(self.style.SUCCESS("Demo data ready."))
