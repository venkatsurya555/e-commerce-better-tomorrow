"""Tests for product models, filtering, search, sorting, and detail views."""
from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from .models import Category, Product
from .services import filter_products, validate_product_stock


class ProductsAppTests(TestCase):
    def setUp(self):
        self.lighting = Category.objects.create(name="Lighting", slug="lighting", accent_color="#E43D12")
        self.ceramics = Category.objects.create(name="Ceramics", slug="ceramics", accent_color="#FFA2B6")
        self.lamp = Product.objects.create(
            name="Solis Lamp",
            description="Warm glowing dome lamp",
            price=Decimal("148.00"),
            compare_at_price=Decimal("180.00"),
            category=self.lighting,
            stock=5,
            rating=Decimal("4.9"),
        )
        self.vase = Product.objects.create(
            name="Blush Vase",
            description="Sculptural ceramic amphora",
            price=Decimal("74.00"),
            category=self.ceramics,
            stock=0,
            rating=Decimal("4.5"),
        )

    def test_discount_percentage_property(self):
        self.assertTrue(self.lamp.has_discount)
        self.assertEqual(self.lamp.discount_percentage, 18)
        self.assertFalse(self.vase.has_discount)

    def test_filter_by_category_and_search(self):
        results = filter_products(category_slug="lighting", search_query="Solis")
        self.assertEqual(list(results), [self.lamp])

    def test_sort_by_price_asc_and_desc(self):
        asc = list(filter_products(sort_by="price_asc"))
        desc = list(filter_products(sort_by="price_desc"))
        self.assertEqual(asc, [self.vase, self.lamp])
        self.assertEqual(desc, [self.lamp, self.vase])

    def test_in_stock_only_filter(self):
        results = list(filter_products(in_stock_only=True))
        self.assertEqual(results, [self.lamp])

    def test_stock_validation_service(self):
        ok, _ = validate_product_stock(self.lamp, 3)
        self.assertTrue(ok)
        ok_over, msg_over = validate_product_stock(self.lamp, 99)
        self.assertFalse(ok_over)
        self.assertIn("Only 5", msg_over)
        ok_zero, msg_zero = validate_product_stock(self.vase, 1)
        self.assertFalse(ok_zero)
        self.assertIn("out of stock", msg_zero)

    def test_product_list_and_detail_views(self):
        res_list = self.client.get(reverse("products:list"))
        self.assertEqual(res_list.status_code, 200)
        self.assertContains(res_list, "Solis Lamp")

        res_empty = self.client.get(reverse("products:list") + "?q=nonexistentxyz")
        self.assertContains(res_empty, "No matching objects found")

        res_detail = self.client.get(self.lamp.get_absolute_url())
        self.assertEqual(res_detail.status_code, 200)
        self.assertContains(res_detail, "Solis Lamp")
