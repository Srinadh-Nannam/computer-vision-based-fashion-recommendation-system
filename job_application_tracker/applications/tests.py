from datetime import date

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from applications.models import JobApplication
from interviews.models import Interview
from notifications.models import Notification


class ApplicationAccessTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user(username="owner", password="StrongPassword123!")
        self.other_user = User.objects.create_user(username="other", password="StrongPassword123!")
        self.application = JobApplication.objects.create(
            user=self.owner,
            company_name="Example Co",
            job_title="Backend Developer",
            applied_date=date(2026, 1, 10),
        )

    def test_dashboard_requires_login(self):
        response = self.client.get(reverse("dashboard"))
        self.assertRedirects(response, f"{reverse('login')}?next={reverse('dashboard')}")

    def test_application_records_are_isolated(self):
        self.client.login(username="other", password="StrongPassword123!")
        self.assertEqual(self.client.get(reverse("application_list")).context["page_obj"].paginator.count, 0)
        self.assertEqual(self.client.get(
            reverse("application_detail", args=(self.application.pk,))
        ).status_code, 404)
        self.assertEqual(self.client.get(
            reverse("application_update", args=(self.application.pk,))
        ).status_code, 404)
        self.assertEqual(self.client.get(
            reverse("application_delete", args=(self.application.pk,))
        ).status_code, 404)

    def test_create_assigns_current_user_and_creates_follow_up_reminder(self):
        self.client.login(username="owner", password="StrongPassword123!")
        response = self.client.post(reverse("application_create"), {
            "company_name": "Acme",
            "job_title": "Engineer",
            "location": "Remote",
            "job_type": "full_time",
            "work_mode": "remote",
            "applied_date": "2026-02-01",
            "status": "applied",
            "follow_up_date": "2026-02-08",
        })
        created = JobApplication.objects.get(company_name="Acme")
        self.assertEqual(created.user, self.owner)
        self.assertRedirects(response, reverse("application_detail", args=(created.pk,)))
        self.assertTrue(Notification.objects.filter(
            user=self.owner, application=created, kind=Notification.Kind.FOLLOW_UP, is_read=False
        ).exists())

    def test_interview_urls_are_scoped_through_application_owner(self):
        interview = Interview.objects.create(
            application=self.application,
            scheduled_date=date(2026, 2, 1),
            scheduled_time="10:00",
        )
        self.client.login(username="other", password="StrongPassword123!")
        self.assertEqual(self.client.get(
            reverse("interview_update", args=(interview.pk,))
        ).status_code, 404)
        self.assertEqual(self.client.get(
            reverse("interview_delete", args=(interview.pk,))
        ).status_code, 404)

    def test_dashboard_and_detail_templates_render_for_owner(self):
        self.client.login(username="owner", password="StrongPassword123!")
        self.assertEqual(self.client.get(reverse("dashboard")).status_code, 200)
        response = self.client.get(reverse("application_detail", args=(self.application.pk,)))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Backend Developer")

    def test_owner_pages_render(self):
        self.client.login(username="owner", password="StrongPassword123!")
        for url in (
            reverse("application_list"),
            reverse("application_create"),
            reverse("profile"),
            reverse("notification_list"),
        ):
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_csv_export_contains_only_signed_in_users_records(self):
        JobApplication.objects.create(
            user=self.other_user,
            company_name="Private Co",
            job_title="Private role",
            applied_date=date(2026, 1, 11),
        )
        self.client.login(username="owner", password="StrongPassword123!")
        response = self.client.get(reverse("export_applications_csv"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Example Co")
        self.assertNotContains(response, "Private Co")

    def test_user_cannot_mark_another_users_notification_read(self):
        notification = Notification.objects.create(user=self.owner, title="Private reminder")
        self.client.login(username="other", password="StrongPassword123!")
        response = self.client.post(reverse("mark_notification_read", args=(notification.pk,)))
        self.assertEqual(response.status_code, 404)
        notification.refresh_from_db()
        self.assertFalse(notification.is_read)
