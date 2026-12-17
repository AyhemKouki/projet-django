from django.conf import settings
from django.db import models
from django.db.models import Q
from django.urls import reverse


class PointTransaction(models.Model):
    """A single EcoPoints movement: earning, spending or adjusting points.

    The unique constraints make sure a reward (for example a verified report)
    can only be paid once per user, which prevents duplicate point awards.
    """

    TYPE_CHOICES = [
        ("report_verified", "Verified report"),
        ("activity_participation", "Activity participation"),
        ("cleanup_activity", "Cleanup activity"),
        ("reward_redemption", "Reward redemption"),
        ("bonus", "Admin bonus"),
        ("adjustment", "Manual adjustment"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="point_transactions",
        verbose_name="User",
    )
    amount = models.IntegerField("Amount (points)", help_text="Positive to earn, negative to spend.")
    transaction_type = models.CharField(
        "Type",
        max_length=30,
        choices=TYPE_CHOICES,
        default="bonus",
    )
    description = models.CharField("Description", max_length=255, blank=True)
    report = models.ForeignKey(
        "reports.PollutionReport",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="point_transactions",
        verbose_name="Report",
    )
    activity = models.ForeignKey(
        "activities.EnvironmentalActivity",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="point_transactions",
        verbose_name="Activity",
    )
    created_at = models.DateTimeField("Created at", auto_now_add=True)

    class Meta:
        verbose_name = "Point transaction"
        verbose_name_plural = "Point transactions"
        ordering = ["-created_at"]
        constraints = [
            # One award per report per user.
            models.UniqueConstraint(
                fields=["user", "report", "transaction_type"],
                condition=Q(transaction_type="report_verified")
                & Q(report__isnull=False),
                name="unique_report_points_per_user",
            ),
            # One award per activity per user.
            models.UniqueConstraint(
                fields=["user", "activity", "transaction_type"],
                condition=Q(activity__isnull=False),
                name="unique_activity_points_per_user",
            ),
        ]
        indexes = [
            models.Index(fields=["user", "-created_at"]),
            models.Index(fields=["transaction_type"]),
        ]

    def __str__(self):
        return f"{self.user.username}: {self.amount:+d} pts ({self.get_transaction_type_display()})"

    @property
    def is_earning(self):
        return self.amount > 0


class Reward(models.Model):
    """An item a citizen can buy with EcoPoints."""

    name = models.CharField("Reward name", max_length=150)
    description = models.TextField("Description", blank=True)
    points_cost = models.PositiveIntegerField("Points cost", help_text="Points required to redeem.")
    image = models.ImageField("Image", upload_to="rewards/%Y/%m/%d/", blank=True, null=True)
    stock = models.PositiveIntegerField(
        "Stock",
        default=100,
        help_text="How many are available. Leave the value high for unlimited stock.",
    )
    is_active = models.BooleanField("Active", default=True)
    created_at = models.DateTimeField("Created at", auto_now_add=True)
    updated_at = models.DateTimeField("Updated at", auto_now=True)

    class Meta:
        verbose_name = "Reward"
        verbose_name_plural = "Rewards"
        ordering = ["points_cost"]

    def __str__(self):
        return f"{self.name} ({self.points_cost} pts)"

    def get_absolute_url(self):
        return reverse("rewards:reward_detail", args=[self.pk])

    @property
    def is_available(self):
        return self.is_active and (self.stock is None or self.stock > 0)


class RewardRedemption(models.Model):
    """A citizen's purchase of a reward with EcoPoints."""

    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("completed", "Completed"),
        ("cancelled", "Cancelled"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="reward_redemptions",
        verbose_name="User",
    )
    reward = models.ForeignKey(
        Reward,
        on_delete=models.CASCADE,
        related_name="redemptions",
        verbose_name="Reward",
    )
    points_spent = models.PositiveIntegerField("Points spent")
    status = models.CharField(
        "Status",
        max_length=20,
        choices=STATUS_CHOICES,
        default="pending",
    )
    created_at = models.DateTimeField("Created at", auto_now_add=True)
    updated_at = models.DateTimeField("Updated at", auto_now=True)

    class Meta:
        verbose_name = "Reward redemption"
        verbose_name_plural = "Reward redemptions"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.user.username} bought {self.reward.name}"