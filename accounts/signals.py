from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Profile
from django.contrib.auth import get_user_model

User = get_user_model()


@receiver(post_save, sender=User)
def create_profile_for_new_user(sender, instance, created, **kwargs):
    """Create an empty profile whenever a new account is created."""
    if created:
        Profile.objects.get_or_create(user=instance)