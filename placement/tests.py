"""Automated tests. Run with:  python manage.py test"""
from datetime import date, timedelta

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse

from accounts.models import User
from companies.models import Company, Job
from students.models import StudentProfile

from .models import Application, Interview, PlacementRecord
from .utils import change_status, eligible_students

def make_student(username="stu", approved=True, domain="Python", year=None, pct=70):
    year = year or date.today().year
    user = User.objects.create_user(username, f"{username}@x.com", "Pass@12345", role=User.STUDENT, is_approved=approved)
    profile = StudentProfile.objects.create(
        user=user, domain=domain, passout_year=year, percentage=pct,
        status=StudentProfile.APPROVED if approved else StudentProfile.REGISTERED,
        resume=SimpleUploadedFile("r.pdf", b"%PDF-1.4 x"),
    )
    return user, profile


def make_company(username="comp"):
    user = User.objects.create_user(username, f"{username}@x.com", "Pass@12345", role=User.COMPANY, is_approved=True)
    return user, Company.objects.create(user=user, name=f"{username} Ltd", location="Pune", domain="Python")


def make_job(company, **kw):
    data = dict(company=company, position="Dev", domain="Python", qualification="B.Tech", package=5,
                location="Pune", required_skills="Python", min_percentage=60,
                eligible_passout_year=date.today().year, last_date=date.today() + timedelta(days=5))
    data.update(kw)
    return Job.objects.create(**data)


@override_settings(MEDIA_ROOT="/tmp/placement_test_media")
class PlacementTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser("boss", "b@x.com", "Pass@12345")
        self.stu_user, self.stu = make_student()
        self.comp_user, self.company = make_company()
        self.job = make_job(self.company)

    # ---------- registration & login
    def test_student_registration_needs_approval(self):
        resp = self.client.post(reverse("accounts:student_register"), {
            "username": "newstu", "first_name": "A", "last_name": "B", "email": "n@x.com", "phone": "9876543210",
            "passout_year": date.today().year, "domain": "Python",
            "password1": "Strong@Pass123", "password2": "Strong@Pass123",
        })
        self.assertEqual(resp.status_code, 302)
        user = User.objects.get(username="newstu")
        self.assertFalse(user.is_approved)
        resp = self.client.post(reverse("accounts:login"), {"username": "newstu", "password": "Strong@Pass123"})
        self.assertContains(resp, "waiting for admin approval")

    def test_admin_approves_student(self):
        user, profile = make_student("pend", approved=False)
        self.client.login(username="boss", password="Pass@12345")
        self.client.post(reverse("placement:approve", args=[user.pk]))
        user.refresh_from_db(); profile.refresh_from_db()
        self.assertTrue(user.is_approved)
        self.assertEqual(profile.status, StudentProfile.APPROVED)

    # ---------- role based access
    def test_student_cannot_open_admin_pages(self):
        self.client.login(username="stu", password="Pass@12345")
        resp = self.client.get(reverse("placement:dashboard"))
        self.assertEqual(resp.status_code, 302)

    def test_company_cannot_open_student_pages(self):
        self.client.login(username="comp", password="Pass@12345")
        self.assertEqual(self.client.get(reverse("students:jobs")).status_code, 302)

    def test_anonymous_redirected_to_login(self):
        resp = self.client.get(reverse("students:dashboard"))
        self.assertEqual(resp.status_code, 302)
        self.assertIn("/login/", resp.url)

    # ---------- eligibility
    def test_eligibility_filter(self):
        _, wrong_domain = make_student("s2", domain="Java")
        _, wrong_year = make_student("s3", year=date.today().year + 1)
        _, low_pct = make_student("s4", pct=40)
        ids = set(eligible_students(self.job).values_list("pk", flat=True))
        self.assertIn(self.stu.pk, ids)
        for s in (wrong_domain, wrong_year, low_pct):
            self.assertNotIn(s.pk, ids)

    # ---------- applying
    def test_student_can_apply_once(self):
        self.client.login(username="stu", password="Pass@12345")
        self.client.post(reverse("students:apply", args=[self.job.pk]))
        self.client.post(reverse("students:apply", args=[self.job.pk]))
        self.assertEqual(Application.objects.filter(student=self.stu, job=self.job).count(), 1)

    def test_ineligible_student_cannot_apply(self):
        user, profile = make_student("low", pct=30)
        self.client.login(username="low", password="Pass@12345")
        self.client.post(reverse("students:apply", args=[self.job.pk]))
        self.assertFalse(Application.objects.filter(student=profile).exists())

    def test_opted_out_student_cannot_apply(self):
        self.stu.status = StudentProfile.OPTED_OUT
        self.stu.save()
        self.client.login(username="stu", password="Pass@12345")
        self.client.post(reverse("students:apply", args=[self.job.pk]))
        self.assertFalse(Application.objects.exists())

    def test_opt_out_toggle(self):
        self.client.login(username="stu", password="Pass@12345")
        self.client.post(reverse("students:opt_out"))
        self.stu.refresh_from_db()
        self.assertEqual(self.stu.status, StudentProfile.OPTED_OUT)

    # ---------- job posting notifies
    def test_company_posting_job_notifies_eligible(self):
        self.client.login(username="comp", password="Pass@12345")
        self.client.post(reverse("companies:job_add"), {
            "position": "Tester", "domain": "Python", "qualification": "B.Tech", "package": "4",
            "location": "Pune", "contract_type": "Full Time", "required_skills": "Python",
            "experience": "Fresher", "min_percentage": "50", "eligible_passout_year": date.today().year,
            "last_date": (date.today() + timedelta(days=3)).isoformat(), "is_active": "on",
        })
        self.assertTrue(Job.objects.filter(position="Tester").exists())
        self.assertTrue(self.stu_user.notifications.filter(message__icontains="Tester").exists())

    # ---------- interview, selected, rejected
    def test_interview_scheduling(self):
        app = Application.objects.create(student=self.stu, job=self.job)
        self.client.login(username="boss", password="Pass@12345")
        self.client.post(reverse("placement:interview_add", args=[app.pk]), {
            "date": (date.today() + timedelta(days=2)).isoformat(), "time": "10:30",
            "location": "Seminar Hall", "mode": "Offline", "notes": "",
        })
        app.refresh_from_db()
        self.assertEqual(app.status, Application.INTERVIEW)
        self.assertEqual(Interview.objects.count(), 1)

    def test_selected_creates_placement_history(self):
        app = Application.objects.create(student=self.stu, job=self.job)
        change_status(app, Application.SELECTED)
        self.stu.refresh_from_db()
        self.assertTrue(self.stu.is_placed)
        self.assertEqual(PlacementRecord.objects.count(), 1)

    def test_rejected_status(self):
        app = Application.objects.create(student=self.stu, job=self.job)
        change_status(app, Application.REJECTED, "Not a fit")
        app.refresh_from_db()
        self.assertEqual(app.status, Application.REJECTED)
        self.assertFalse(PlacementRecord.objects.exists())

    def test_company_can_update_only_own_applications(self):
        other_user, other_company = make_company("other")
        app = Application.objects.create(student=self.stu, job=self.job)
        self.client.login(username="other", password="Pass@12345")
        resp = self.client.get(reverse("companies:application_update", args=[app.pk]))
        self.assertEqual(resp.status_code, 404)

    # ---------- file validation
    def test_resume_must_be_pdf(self):
        self.client.login(username="stu", password="Pass@12345")
        bad = SimpleUploadedFile("cv.txt", b"hello")
        resp = self.client.post(reverse("students:profile_edit"), {
            "phone": "9876543210", "percentage": "70", "resume": bad,
        })
        self.assertContains(resp, "Only PDF files are allowed")

    # ---------- company login page
    def test_company_login_with_username(self):
        resp = self.client.post(reverse("accounts:company_login"), {"username": "comp", "password": "Pass@12345"})
        self.assertRedirects(resp, reverse("accounts:dashboard_redirect"), fetch_redirect_response=False)
        self.assertEqual(int(self.client.session["_auth_user_id"]), self.comp_user.pk)

    def test_company_login_with_email(self):
        resp = self.client.post(reverse("accounts:company_login"), {"username": "COMP@x.com", "password": "Pass@12345"})
        self.assertEqual(resp.status_code, 302)

    def test_company_login_wrong_password(self):
        resp = self.client.post(reverse("accounts:company_login"), {"username": "comp", "password": "wrong"})
        self.assertEqual(resp.status_code, 200)
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_student_cannot_use_company_login(self):
        resp = self.client.post(reverse("accounts:company_login"), {"username": "stu", "password": "Pass@12345"})
        self.assertContains(resp, "only for companies")
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_unapproved_company_cannot_login(self):
        self.comp_user.is_approved = False
        self.comp_user.save()
        resp = self.client.post(reverse("accounts:company_login"), {"username": "comp", "password": "Pass@12345"})
        self.assertContains(resp, "waiting for admin approval")

    def test_forgot_password_sends_email(self):
        from django.core import mail
        self.client.post(reverse("accounts:password_reset"), {"email": "comp@x.com"})
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("/password/reset/", mail.outbox[0].body)

    def test_company_dashboard_shows_profile(self):
        self.client.login(username="comp", password="Pass@12345")
        resp = self.client.get(reverse("companies:dashboard"))
        self.assertContains(resp, "Company Profile")
        self.assertContains(resp, self.company.company_id)

    # ---------- dashboard
    def test_dashboard_loads(self):
        self.client.login(username="boss", password="Pass@12345")
        resp = self.client.get(reverse("placement:dashboard"))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Total Companies")
