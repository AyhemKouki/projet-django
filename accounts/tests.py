from django.contrib.auth import get_user_model
from django.test import TestCase

from .models import Profile

User = get_user_model()


class ProfileTests(TestCase):
    def test_profile_is_automatically_created_for_new_user(self):
        user = User.objects.create_user(username="member", password="Pass12345!")
        self.assertTrue(Profile.objects.filter(user=user).exists())