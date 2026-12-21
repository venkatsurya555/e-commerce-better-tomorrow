"""DRF API tests for product listing, details, order creation, and order retrieval."""
from decimal import Decimal

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from apps.products.models import Category, Product


class StoreAPITests(APITestCase):
    def setUp(self):
        self.cat = Category.objects.create(name="Lighting", slug="lighting")
        self.lamp = Product.objects.create(
            name="Halo Lamp",
            description="Pleated brass desk lamp",
            price=Decimal("165.00"),
            category=self.cat,
            stock=4,
        )
        self.sold_out = Product.objects.create(
            name="Archive Print",
            description="Limited framed art print",
            price=Decimal("54.00"),
            category=self.cat,
            stock=0,
        )

    def test_get_products_list_and_detail(self):
        list_res = self.client.get(reverse("api:product-list"))
        self.assertEqual(list_res.status_code, status.HTTP_200_OK)
        self.assertEqual(list_res.data["count"], 2)

        detail_res = self.client.get(reverse("api:product-detail", args=[self.lamp.pk]))
        self.assertEqual(detail_res.status_code, status.HTTP_200_OK)
        self.assertEqual(detail_res.data["product"]["name"], "Halo Lamp")

        missing_res = self.client.get(reverse("api:product-detail", args=[99999]))
        self.assertEqual(missing_res.status_code, status.HTTP_404_NOT_FOUND)

    def test_create_and_retrieve_order_api(self):
        payload = {
            "customer_name": "Elena Rostova",
            "email": "elena@example.com",
            "phone": "+1 555 890 1234",
            "delivery_address": "77 Studio Plaza",
            "city": "Brooklyn",
            "state": "NY",
            "postal_code": "11201",
            "payment_method": "cod",
            "items": [{"product_id": self.lamp.pk, "quantity": 1}],
        }
        create_res = self.client.post(reverse("api:order-create"), payload, format="json")
        self.assertEqual(create_res.status_code, status.HTTP_201_CREATED)
        self.assertTrue(create_res.data["ok"])
        order_data = create_res.data["order"]
        self.assertEqual(order_data["total"], "165.00")
        self.assertEqual(order_data["delivery_fee"], "0.00")

        # Stock decremented
        self.lamp.refresh_from_db()
        self.assertEqual(self.lamp.stock, 3)

        # Retrieve order
        get_res = self.client.get(reverse("api:order-detail", args=[order_data["order_id"]]))
        self.assertEqual(get_res.status_code, status.HTTP_200_OK)
        self.assertEqual(get_res.data["order"]["customer_name"], "Elena Rostova")

    def test_create_order_rejects_invalid_details_and_unavailable_stock(self):
        bad_res = self.client.post(
            reverse("api:order-create"),
            {"customer_name": "A", "email": "invalid", "items": []},
            format="json",
        )
        self.assertEqual(bad_res.status_code, status.HTTP_400_BAD_REQUEST)

        oom_payload = {
            "customer_name": "Elena Rostova",
            "email": "elena@example.com",
            "phone": "+1 555 890 1234",
            "delivery_address": "77 Studio Plaza",
            "city": "Brooklyn",
            "state": "NY",
            "postal_code": "11201",
            "payment_method": "cod",
            "items": [{"product_id": self.sold_out.pk, "quantity": 1}],
        }
        oom_res = self.client.post(reverse("api:order-create"), oom_payload, format="json")
        self.assertEqual(oom_res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("out of stock", oom_res.data["error"].lower())

    def test_retrieve_invalid_order_id_returns_404(self):
        res = self.client.get(reverse("api:order-detail", args=["PML-DOES-NOT-EXIST"]))
        self.assertEqual(res.status_code, status.HTTP_404_NOT_FOUND)
