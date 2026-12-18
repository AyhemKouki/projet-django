from django.db import models
from django.contrib.auth import get_user_model
from django.urls import reverse


User = get_user_model()


class PollutionCategory(models.Model):
    """Environmental pollution categories reported in Tunisia."""
    name = models.CharField("Category name", max_length=100)
    slug = models.SlugField("URL slug", max_length=100, unique=True)
    description = models.TextField("Brief description", blank=True)
    icon = models.CharField("Bootstrap icon", max_length=50, default="bi-bottle")

    class Meta:
        verbose_name = "Pollution category"
        verbose_name_plural = "Pollution categories"
        ordering = ["name"]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("reports:category_list", args=[self.slug])


class PollutionReport(models.Model):
    """A citizen-submitted pollution report."""
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("under_review", "Under Review"),
        ("verified", "Verified"),
        ("assigned", "Assigned"),
        ("in_progress", "In Progress"),
        ("resolved", "Resolved"),
        ("rejected", "Rejected"),
    ]

    title = models.CharField("Report title", max_length=200)
    description = models.TextField("Description", help_text="Describe the pollution incident")
    category = models.ForeignKey(
        PollutionCategory,
        on_delete=models.CASCADE,
        related_name="reports",
        verbose_name="Pollution category",
    )
    reporter = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="reports",
        verbose_name="Reporter",
    )
    latitude = models.DecimalField(
        "Latitude",
        max_digits=9,
        decimal_places=6,
        help_text="Decimal degrees (e.g. 36.8065)",
    )
    longitude = models.DecimalField(
        "Longitude",
        max_digits=9,
        decimal_places=6,
        help_text="Decimal degrees (e.g. 10.1815)",
    )
    address = models.CharField(
        "Location name / address",
        max_length=300,
        blank=True,
        help_text="Street name, landmark, or city district",
    )
    photograph = models.ImageField(
        "Report photograph",
        upload_to="report_photos/%Y/%m/%d/",
        blank=True,
        null=True,
        help_text="Upload a photo of the pollution incident (max 5MB).",
    )
    status = models.CharField(
        "Report status",
        max_length=20,
        choices=STATUS_CHOICES,
        default="pending",
        help_text="Current progress of the report through the verification workflow.",
    )
    created_at = models.DateTimeField("Created at", auto_now_add=True)
    updated_at = models.DateTimeField("Updated at", auto_now=True)
    verified_at = models.DateTimeField("Verified at", null=True, blank=True)
    municipality = models.ForeignKey(
        "municipalities.Municipality",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reports",
        verbose_name="Municipality",
    )

    class Meta:
        verbose_name = "Pollution report"
        verbose_name_plural = "Pollution reports"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["status"]),
            models.Index(fields=["-created_at"]),
        ]

    def __str__(self):
        return f"{self.title} ({self.category.name})"

    @property
    def latitude_display(self):
        """Latitude for display, with a dot decimal separator."""
        return f"{float(self.latitude):.6f}".rstrip("0").rstrip(".")

    @property
    def longitude_display(self):
        """Longitude for display, with a dot decimal separator."""
        return f"{float(self.longitude):.6f}".rstrip("0").rstrip(".")

    def get_absolute_url(self):
        return reverse("reports:report_detail", args=[self.pk])

    @property
    def status_badge_class(self):
        mapping = {
            "pending": "status-pending",
            "under_review": "status-under-review",
            "verified": "status-verified",
            "assigned": "status-assigned",
            "in_progress": "status-in-progress",
            "resolved": "status-resolved",
            "rejected": "status-rejected",
        }
        return mapping.get(self.status, "status-pending")

    @property
    def status_bg_color(self):
        mapping = {
            "pending": "#fff3cd",
            "under_review": "#cfe2ff",
            "verified": "#d1fae5",
            "assigned": "#e2d9f3",
            "in_progress": "#ffe5b4",
            "resolved": "#d1fae5",
            "rejected": "#f8d7da",
        }
        return mapping.get(self.status, "#fff")

    @property
    def status_text_color(self):
        mapping = {
            "pending": "#664d03",
            "under_review": "#084298",
            "verified": "#0f5132",
            "assigned": "#51328b",
            "in_progress": "#664d03",
            "resolved": "#0f5132",
            "rejected": "#842029",
        }
        return mapping.get(self.status, "#212529")