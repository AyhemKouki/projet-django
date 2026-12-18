from django.test import TestCase
from django.urls import reverse
from municipalities.models import Municipality


class MunicipalityTests(TestCase):
    def setUp(self):
        self.municipality = Municipality.objects.create(
            name="Tunis Municipality",
            slug="tunis-municipality",
            region="Tunis"
        )

    def test_municipality_list_view(self):
        response = self.client.get(reverse("municipalities:list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Tunis Municipality")

    def test_municipality_detail_view(self):
        response = self.client.get(reverse("municipalities:detail", args=[self.municipality.slug]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Tunis Municipality")
        self.assertContains(response, "Tunis")
