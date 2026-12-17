from django.db import models
from django.urls import reverse


class Municipality(models.Model):
    """A local municipality that handles cleaning and pollution reports."""

    name = models.CharField("Municipality name", max_length=150, unique=True)
    slug = models.SlugField("URL slug", max_length=120, unique=True)
    region = models.CharField("Region / governorate", max_length=150, blank=True)
    address = models.CharField("Address", max_length=255, blank=True)
    phone = models.CharField("Phone number", max_length=30, blank=True)
    email = models.EmailField("Email", blank=True)
    description = models.TextField("Description", blank=True)
    created_at = models.DateTimeField("Created at", auto_now_add=True)
    updated_at = models.DateTimeField("Updated at", auto_now=True)

    class Meta:
        verbose_name = "Municipality"
        verbose_name_plural = "Municipalities"
        ordering = ["name"]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("municipalities:detail", args=[self.slug])


class CleaningTask(models.Model):
    """A cleaning intervention planned or completed by a municipality."""

    STATUS_CHOICES = [
        ("planned", "Planned"),
        ("assigned", "Assigned"),
        ("in_progress", "In Progress"),
        ("completed", "Completed"),
        ("cancelled", "Cancelled"),
    ]

    municipality = models.ForeignKey(
        Municipality,
        on_delete=models.CASCADE,
        related_name="cleaning_tasks",
        verbose_name="Municipality",
    )
    title = models.CharField("Task title", max_length=200)
    description = models.TextField("Description", blank=True)
    status = models.CharField(
        "Status",
        max_length=20,
        choices=STATUS_CHOICES,
        default="planned",
    )
    # The report this task fixes, when it is tied to a pollution report.
    pollution_report = models.ForeignKey(
        "reports.PollutionReport",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="cleaning_tasks",
        verbose_name="Pollution report",
    )
    scheduled_date = models.DateField("Scheduled date", null=True, blank=True)
    completed_date = models.DateField("Completed date", null=True, blank=True)
    team_leader = models.CharField("Team leader", max_length=150, blank=True)
    team_size = models.PositiveIntegerField("Team size", default=0)
    notes = models.TextField("Notes", blank=True)
    created_at = models.DateTimeField("Created at", auto_now_add=True)
    updated_at = models.DateTimeField("Updated at", auto_now=True)

    class Meta:
        verbose_name = "Cleaning task"
        verbose_name_plural = "Cleaning tasks"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["status"]),
            models.Index(fields=["municipality", "status"]),
        ]

    def __str__(self):
        return self.title

    @property
    def is_completed(self):
        return self.status == "completed"