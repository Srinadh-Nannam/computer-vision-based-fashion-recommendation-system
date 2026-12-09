from datetime import date, time

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Application, Interview, Notification, Profile


class TrackerViewsTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="alex",
            email="alex@example.com",
            password="SecurePass-713!",
            first_name="Alex",
        )
        self.application = Application.objects.create(
            user=self.user,
            company_name="Northstar",
            job_title="Product Designer",
            location="Remote",
            job_type=Application.JobType.FULL_TIME,
            work_mode=Application.WorkMode.REMOTE,
            applied_date=date(2026, 6, 10),
            status=Application.Status.APPLIED,
        )

    def test_landing_page_renders_public_content(self):
        response = self.client.get(reverse("landing"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Your next opportunity")
        self.assertContains(response, "Start tracking for free")

    def test_dashboard_and_reports_render_with_chart_data(self):
        self.client.force_login(self.user)
        Interview.objects.create(
            user=self.user,
            application=self.application,
            interview_date=date(2026, 6, 20),
            interview_time=time(10, 30),
            round_name="First round",
        )
        dashboard = self.client.get(reverse("dashboard"))
        self.assertEqual(dashboard.status_code, 200)
        self.assertContains(dashboard, "Product Designer")
        self.assertContains(dashboard, 'id="interviewChart"')
        self.assertEqual(dashboard.context["total_count"], 1)

        report = self.client.get(reverse("reports"))
        self.assertEqual(report.status_code, 200)
        self.assertContains(report, "Export CSV")
        self.assertEqual(report.context["interview_total"], 1)

    def test_application_search_filters_and_paginates(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse("application_list"), {"q": "Northstar"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(list(response.context["applications"]), [self.application])

        response = self.client.get(reverse("application_list"), {"status": "rejected"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["applications"].paginator.count, 0)

    def test_user_cannot_view_or_delete_another_users_application(self):
        another_user = User.objects.create_user(username="other", password="SecurePass-819!")
        other_application = Application.objects.create(
            user=another_user,
            company_name="Private Co",
            job_title="Private role",
            applied_date=date(2026, 6, 12),
        )
        self.client.force_login(self.user)

        self.assertEqual(
            self.client.get(reverse("application_detail", args=[other_application.pk])).status_code,
            404,
        )
        self.assertEqual(
            self.client.post(reverse("application_delete", args=[other_application.pk])).status_code,
            404,
        )
        self.assertTrue(Application.objects.filter(pk=other_application.pk).exists())

    def test_create_application_and_delete_with_post(self):
        self.client.force_login(self.user)
        response = self.client.post(
            reverse("application_create"),
            {
                "company_name": "Brightside",
                "job_title": "Researcher",
                "location": "New York",
                "job_type": "full_time",
                "work_mode": "hybrid",
                "salary": "",
                "applied_date": "2026-06-15",
                "status": "applied",
                "job_url": "",
                "description": "",
                "recruiter_name": "",
                "recruiter_email": "",
                "notes": "",
            },
        )
        created = Application.objects.get(company_name="Brightside")
        self.assertEqual(created.user, self.user)
        self.assertRedirects(response, created.get_absolute_url())
        response = self.client.post(reverse("application_delete", args=[created.pk]))
        self.assertRedirects(response, reverse("application_list"))
        self.assertFalse(Application.objects.filter(pk=created.pk).exists())

    def test_login_accepts_email_and_remember_setting(self):
        response = self.client.post(
            reverse("login"),
            {"username": "alex@example.com", "password": "SecurePass-713!", "remember": "on"},
        )
        self.assertRedirects(response, reverse("dashboard"))
        self.assertEqual(str(self.client.session["_auth_user_id"]), str(self.user.pk))
        self.assertGreater(self.client.session.get_expiry_age(), 60 * 60 * 24 * 13)

    def test_interview_creation_creates_notification_and_only_uses_own_jobs(self):
        another_user = User.objects.create_user(username="someone", password="SecurePass-019!")
        private_application = Application.objects.create(
            user=another_user,
            company_name="Private Co",
            job_title="Private role",
            applied_date=date(2026, 6, 12),
        )
        self.client.force_login(self.user)
        form_page = self.client.get(reverse("interview_create"))
        self.assertEqual(form_page.status_code, 200)
        self.assertContains(form_page, self.application.company_name)
        self.assertNotContains(form_page, private_application.company_name)

        response = self.client.post(
            reverse("interview_create"),
            {
                "application": self.application.pk,
                "interview_date": "2026-06-25",
                "interview_time": "13:00",
                "round_name": "Portfolio review",
                "mode": "Video",
                "meeting_link": "",
                "interviewer_name": "",
                "interviewer_email": "",
                "status": "scheduled",
                "notes": "",
            },
        )
        self.assertRedirects(response, reverse("interview_list"))
        self.assertEqual(Interview.objects.filter(user=self.user).count(), 1)
        notice = Notification.objects.get(user=self.user)
        self.assertEqual(notice.kind, Notification.Kind.INTERVIEW)
        self.assertEqual(notice.application, self.application)

    def test_profile_and_notifications_pages_render(self):
        Profile.objects.create(user=self.user)
        Notification.objects.create(
            user=self.user,
            title="Application update",
            message="Your application is ready for a follow-up.",
            application=self.application,
        )
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(reverse("profile")).status_code, 200)
        self.assertEqual(self.client.get(reverse("notification_list")).status_code, 200)

    def test_csv_export_contains_only_signed_in_users_applications(self):
        another_user = User.objects.create_user(username="other", password="SecurePass-019!")
        Application.objects.create(
            user=another_user,
            company_name="Private Co",
            job_title="Private role",
            applied_date=date(2026, 6, 12),
        )
        self.client.force_login(self.user)
        response = self.client.get(reverse("export_applications"))
        self.assertEqual(response["Content-Type"], "text/csv")
        self.assertContains(response, "Northstar")
        self.assertNotContains(response, "Private Co")
