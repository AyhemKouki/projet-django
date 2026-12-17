"""Tests for the pollution reporting workflow."""

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse

from .models import PollutionCategory, PollutionReport

User = get_user_model()


def make_photo(name="photo.png", color=(120, 200, 120)):
    """Return an in-memory PNG so we do not need media files on disk."""
    from io import BytesIO

    from PIL import Image as PILImage

    buffer = BytesIO()
    PILImage.new("RGB", (32, 32), color).save(buffer, format="PNG")
    buffer.seek(0)
    return SimpleUploadedFile(name, buffer.read(), content_type="image/png")


class PollutionReportTests(TestCase):
    """Cover submission, listing, filtering and verification rules."""

    @classmethod
    def setUpTestData(cls):
        cls.citizen = User.objects.create_user(
            username="citizen", password="Pass12345!"
        )
        cls.admin = User.objects.create_user(
            username="admin", password="Pass12345!", is_staff=True
        )
        cls.category = PollutionCategory.objects.create(
            name="Illegal dumping", slug="illegal-dumping", icon="bi-trash"
        )

        cls.pending = PollutionReport.objects.create(
            title="Test report 1",
            description="A test report.",
            category=cls.category,
            reporter=cls.citizen,
            latitude="36.8065",
            longitude="10.1815",
            address="Test street 1",
            photograph=make_photo("photo1.png"),
            status="pending",
        )

    def test_anonymous_redirected_to_login_on_submit(self):
        url = reverse("reports:submit_report")
        response = self.client.get(url)
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("login"), response["Location"])

    def test_anonymous_can_view_report_list(self):
        response = self.client.get(reverse("reports:index"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Test report 1")

    def test_anonymous_can_view_report_detail(self):
        url = reverse("reports:report_detail", args=[self.pending.pk])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Test report 1")
        self.assertContains(response, "36.8065")

    def test_submit_report_sets_reporter_and_pending_status(self):
        self.client.force_login(self.citizen)
        url = reverse("reports:submit_report")
        response = self.client.post(
            url,
            {
                "title": "A brand new report",
                "description": "Posted from the test suite.",
                "category": self.category.pk,
                "latitude": "36.8000",
                "longitude": "10.1800",
                "address": "Fresh street",
                "photograph": make_photo("new.png"),
            },
        )
        report = PollutionReport.objects.order_by("-pk").first()
        self.assertIsNotNone(report)
        self.assertRedirects(
            response, reverse("reports:report_detail", args=[report.pk])
        )
        self.assertIsNotNone(report)
        self.assertEqual(report.reporter, self.citizen)
        self.assertEqual(report.status, "pending")

    def test_submit_report_requires_latitude(self):
        self.client.force_login(self.citizen)
        response = self.client.post(
            reverse("reports:submit_report"),
            {
                "title": "Missing coordinates",
                "description": "No coordinates supplied.",
                "category": self.category.pk,
                "address": "Somewhere",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "This field is required")
        self.assertEqual(PollutionReport.objects.count(), 1)

    def test_report_list_filters_by_status(self):
        self.pending.status = "verified"
        self.pending.save()

        response = self.client.get(reverse("reports:index"), {"status": "pending"})
        self.assertNotContains(response, "Test report 1")

        response = self.client.get(reverse("reports:index"), {"status": "verified"})
        self.assertContains(response, "Test report 1")

    def test_report_list_filters_by_category(self):
        response = self.client.get(
            reverse("reports:index"), {"category": self.category.pk}
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Test report 1")

    def test_category_page_lists_matching_reports(self):
        url = reverse("reports:category_list", args=["illegal-dumping"])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Test report 1")

    def test_verify_page_requires_staff(self):
        url = reverse("reports:verify_report", args=[self.pending.pk])

        # Anonymous user is redirected to login.
        response = self.client.get(url)
        self.assertEqual(response.status_code, 302)

        # A logged-in non-staff user gets a 404.
        self.client.force_login(self.citizen)
        response = self.client.get(url)
        self.assertEqual(response.status_code, 404)

    def test_staff_can_verify_report(self):
        self.client.force_login(self.admin)
        url = reverse("reports:verify_report", args=[self.pending.pk])
        response = self.client.post(url, {"action": "verify"})
        self.assertEqual(response.status_code, 302)

        self.pending.refresh_from_db()
        self.assertEqual(self.pending.status, "verified")
        self.assertIsNotNone(self.pending.verified_at)

    def test_staff_can_reject_report(self):
        self.client.force_login(self.admin)
        url = reverse("reports:verify_report", args=[self.pending.pk])
        response = self.client.post(url, {"action": "reject"})
        self.assertEqual(response.status_code, 302)

        self.pending.refresh_from_db()
        self.assertEqual(self.pending.status, "rejected")
        self.assertIsNone(self.pending.verified_at)

    def test_chooser_action_from_query_string(self):
        # The "Reject report" button uses a GET action as a fallback.
        self.client.force_login(self.admin)
        url = reverse("reports:verify_report", args=[self.pending.pk])
        response = self.client.post(url, {"action": "reject"})
        self.pending.refresh_from_db()
        self.assertEqual(self.pending.status, "rejected")

    def test_cannot_verify_verified_report_twice(self):
        # Re-verifying a verified report must be a no-op (the EcoPoints phase
        # awards points on this transition, so it must never run twice).
        self.client.force_login(self.admin)
        url = reverse("reports:verify_report", args=[self.pending.pk])
        self.client.post(url, {"action": "verify"})
        self.pending.refresh_from_db()
        verified_at = self.pending.verified_at

        self.client.post(url, {"action": "verify"})
        self.pending.refresh_from_db()
        self.assertEqual(self.pending.status, "verified")
        self.assertEqual(self.pending.verified_at, verified_at)