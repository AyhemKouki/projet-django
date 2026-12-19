from django.contrib.auth import get_user_model
from django.db import models
from django.db.models import Sum

User = get_user_model()


class Profile(models.Model):
    """Extra information about a user, stored once per account."""

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="profile",
        verbose_name="User",
    )
    phone = models.CharField("Phone number", max_length=30, blank=True)
    address = models.CharField("Address", max_length=255, blank=True)
    bio = models.TextField("Bio", max_length=500, blank=True)
    avatar = models.ImageField(
        "Avatar",
        upload_to="avatars/%Y/%m/%d/",
        blank=True,
        null=True,
    )
    created_at = models.DateTimeField("Created at", auto_now_add=True)
    updated_at = models.DateTimeField("Updated at", auto_now=True)

    class Meta:
        verbose_name = "Profile"
        verbose_name_plural = "Profiles"

    def __str__(self):
        return f"Profile of {self.user.username}"
    @property
    def total_points(self):
        return self.user.point_transactions.aggregate(total=Sum("amount"))["total"] or 0

