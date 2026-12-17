from django.contrib.auth import get_user_model
from django.db import IntegrityError
from django.db.models import Sum
from django.test import TestCase

from reports.models import PollutionCategory, PollutionReport

from .models import PointTransaction, Reward

User = get_user_model()


class PointTransactionTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="member", password="Pass12345!")

    def test_total_points_can_be_summed(self):
        PointTransaction.objects.create(
            user=self.user, amount=20, transaction_type="report_verified",
            description="Report verified",
        )
        PointTransaction.objects.create(
            user=self.user, amount=-100, transaction_type="reward_redemption",
            description="Reward purchased",
        )
        total = self.user.point_transactions.aggregate(total=Sum("amount"))["total"]
        self.assertEqual(total, -80)

    def test_duplicate_award_for_same_report_is_blocked_by_the_database(self):
        category = PollutionCategory.objects.create(
            name="Illegal dumping", slug="illegal-dumping-test",
        )
        report = PollutionReport.objects.create(
            title="Illegal dumping",
            description="Bags of rubbish in the street",
            category=category,
            reporter=self.user,
            latitude=36.8065,
            longitude=10.1815,
        )
        PointTransaction.objects.create(
            user=self.user,
            report=report,
            amount=20,
            transaction_type="report_verified",
        )
        with self.assertRaises(IntegrityError):
            PointTransaction.objects.create(
                user=self.user,
                report=report,
                amount=20,
                transaction_type="report_verified",
            )

    def test_same_amount_for_a_different_report_is_allowed(self):
        category = PollutionCategory.objects.create(
            name="Air pollution", slug="air-pollution-test",
        )
        first = PollutionReport.objects.create(
            title="Smoke", description="Visible smoke",
            category=category, reporter=self.user,
            latitude=36.8, longitude=10.18,
        )
        second = PollutionReport.objects.create(
            title="Dust", description="Dust in the air",
            category=category, reporter=self.user,
            latitude=36.81, longitude=10.19,
        )
        PointTransaction.objects.create(
            user=self.user, report=first, amount=20, transaction_type="report_verified",
        )
        PointTransaction.objects.create(
            user=self.user, report=second, amount=20, transaction_type="report_verified",
        )
        self.assertEqual(
            PointTransaction.objects.filter(user=self.user).count(), 2
        )


class RewardTests(TestCase):
    def test_reward_is_available_and_has_a_cost(self):
        reward = Reward.objects.create(name="Tree seedling", points_cost=50, stock=5)
        self.assertTrue(reward.is_available)
        self.assertEqual(reward.points_cost, 50)