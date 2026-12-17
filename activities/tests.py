from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone

from .models import ActivityParticipation, EnvironmentalActivity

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