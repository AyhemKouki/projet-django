from django.conf import settings
from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils import timezone


class EnvironmentalActivity(models.Model):
    """An environmental action citizens can join (tree planting, cleanup...)."""

    TYPE_CHOICES = [
        ("cleanup", "Cleanup"),
        ("planting", "Planting"),
        ("awareness", "Awareness campaign"),
        ("collection", "Recycling collection"),
        ("other", "Other"),
    ]

    title = models.CharField("Activity title", max_length=200)
    description = models.TextField("Description")
    activity_type = models.CharField(
        "Type",
        max_length=30,
        choices=TYPE_CHOICES,
        default="cleanup",
    )
    location = models.CharField("Location", max_length=255, blank=True)
    address = models.CharField("Address / place", max_length=300, blank=True)
    start_datetime = models.DateTimeField("Starts at")
    end_datetime = models.DateTimeField("Ends at", null=True, blank=True)
    capacity = models.PositiveIntegerField("Capacity", default=0, help_text="0 means unlimited.")
    points_reward = models.PositiveIntegerField(
        "Points reward",
        default=0,
        help_text="EcoPoints awarded to each participant after verification.",
    )
    municipality = models.ForeignKey(
        "municipalities.Municipality",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="activities",
        verbose_name="Municipality",
    )
    is_active = models.BooleanField("Open for registration", default=True)
    created_at = models.DateTimeField("Created at", auto_now_add=True)
    updated_at = models.DateTimeField("Updated at", auto_now=True)

    class Meta:
        verbose_name = "Environmental activity"
        verbose_name_plural = "Environmental activities"
        ordering = ["start_datetime"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("activities:activity_detail", args=[self.pk])

    @property
    def is_full(self):
        return self.capacity > 0 and self.registrations.count() >= self.capacity

    @property
    def is_future(self):
        return self.start_datetime > timezone.now()


class ActivityParticipation(models.Model):
    """A citizen's registration for an environmental activity."""

    STATUS_CHOICES = [
        ("registered", "Registered"),
        ("attended", "Attended"),
        ("cancelled", "Cancelled"),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="activity_participations",
        verbose_name="User",
    )
    activity = models.ForeignKey(
        EnvironmentalActivity,
        on_delete=models.CASCADE,
        related_name="registrations",
        verbose_name="Activity",
    )
    status = models.CharField(
        "Status",
        max_length=20,
        choices=STATUS_CHOICES,
        default="registered",
    )
    created_at = models.DateTimeField("Created at", auto_now_add=True)
    updated_at = models.DateTimeField("Updated at", auto_now=True)

    class Meta:
        verbose_name = "Activity participation"
        verbose_name_plural = "Activity participations"
        ordering = ["-created_at"]
        constraints = [
            # One registration per user per activity.
            models.UniqueConstraint(
                fields=["user", "activity"],
                name="unique_participation_per_user_activity",
            ),
        ]

    def __str__(self):
        return f"{self.user.username} in {self.activity.title}"