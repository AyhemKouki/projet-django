from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import ActivityParticipation, EnvironmentalActivity
from rewards.models import PointTransaction

User = get_user_model()


class EnvironmentalActivityTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="member", password="Pass12345!")
        self.activity = EnvironmentalActivity.objects.create(
            title="Beach cleanup",
            description="Join the coastal cleanup",
            start_datetime=timezone.now() + timedelta(days=2),
            capacity=1,
            points_reward=30,
        )

    def test_participation_is_unique_per_user_and_activity(self):
        ActivityParticipation.objects.create(user=self.user, activity=self.activity)
        with self.assertRaises(Exception):
            ActivityParticipation.objects.create(user=self.user, activity=self.activity)

    def test_activity_is_full_when_capacity_is_reached(self):
        ActivityParticipation.objects.create(user=self.user, activity=self.activity)
        self.activity.refresh_from_db()
        self.assertTrue(self.activity.is_full)

    def test_participating_awards_points_once(self):
        self.client.login(username="member", password="Pass12345!")
        url = reverse("activities:participate", kwargs={"pk": self.activity.pk})
        self.client.post(url)

        # Points were awarded via a point transaction.
        tx = PointTransaction.objects.filter(
            user=self.user, activity=self.activity,
            transaction_type="activity_participation",
        )
        self.assertEqual(tx.count(), 1)
        self.assertEqual(tx.first().amount, self.activity.points_reward)

    def test_participating_twice_for_same_activity_is_blocked(self):
        self.client.login(username="member", password="Pass12345!")
        url = reverse("activities:participate", kwargs={"pk": self.activity.pk})
        self.client.post(url)
        self.client.post(url)

        # Only one point transaction (the unique constraint prevents duplicates).
        tx_count = PointTransaction.objects.filter(
            user=self.user, activity=self.activity,
        ).count()
        self.assertEqual(tx_count, 1)

    def test_cannot_participate_in_past_activity(self):
        self.activity.start_datetime = timezone.now() - timedelta(days=1)
        self.activity.save()
        self.client.login(username="member", password="Pass12345!")
        url = reverse("activities:participate", kwargs={"pk": self.activity.pk})
        response = self.client.post(url)
        self.assertEqual(response.status_code, 302)
        self.assertEqual(ActivityParticipation.objects.count(), 0)