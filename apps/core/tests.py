"""Tests for homepage rendering and newsletter endpoint."""
import json

from django.test import TestCase
from django.urls import reverse

from apps.products.models import Category, Product


class CoreViewsTests(TestCase):
    def setUp(self):
        self.cat = Category.objects.create(name="Lighting", slug="lighting", accent_color="#E43D12")
        self.product = Product.objects.create(
            name="Solis Lamp",
            slug="solis-lamp",
            description="Sculptural lamp",
            price="148.00",
            category=self.cat,
            stock=10,
            is_featured=True,
            is_trending=True,
            is_new_arrival=True,
            is_bestseller=True,
        )

    def test_homepage_renders_successfully(self):
        response = self.client.get(reverse("core:home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "POMELO")
        self.assertContains(response, "Solis Lamp")
        self.assertContains(response, "Lighting")

    def test_newsletter_valid_email(self):
        response = self.client.post(
            reverse("core:newsletter_subscribe"),
            data=json.dumps({"email": "studio@example.com"}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["ok"])

    def test_newsletter_invalid_email(self):
        response = self.client.post(
            reverse("core:newsletter_subscribe"),
            data=json.dumps({"email": "not-an-email"}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertFalse(response.json()["ok"])
