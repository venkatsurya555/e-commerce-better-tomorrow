"""Unit tests for session cart calculations, stock enforcement, and AJAX endpoints."""
import json
from decimal import Decimal

from django.conf import settings
from django.test import TestCase
from django.urls import reverse

from apps.products.models import Category, Product

from .services import CartService, calculate_delivery_fee, calculate_order_totals


class CartServiceTests(TestCase):
    def setUp(self):
        self.cat = Category.objects.create(name="Ceramics", slug="ceramics")
        self.bowl = Product.objects.create(
            name="Petal Bowl",
            description="Scalloped bowl",
            price=Decimal("50.00"),
            category=self.cat,
            stock=4,
        )
        self.lamp = Product.objects.create(
            name="Solis Lamp",
            description="Orange dome lamp",
            price=Decimal("130.00"),
            category=self.cat,
            stock=6,
        )

    def test_delivery_fee_and_totals_calculation(self):
        self.assertEqual(calculate_delivery_fee(Decimal("0.00")), Decimal("0.00"))
        self.assertEqual(calculate_delivery_fee(Decimal("50.00")), settings.STANDARD_DELIVERY_FEE)
        self.assertEqual(calculate_delivery_fee(settings.FREE_SHIPPING_THRESHOLD), Decimal("0.00"))

        totals_under = calculate_order_totals(Decimal("50.00"))
        self.assertEqual(totals_under["subtotal"], Decimal("50.00"))
        self.assertEqual(totals_under["delivery_fee"], Decimal("9.95"))
        self.assertEqual(totals_under["total"], Decimal("59.95"))

        totals_free = calculate_order_totals(Decimal("130.00"))
        self.assertEqual(totals_free["delivery_fee"], Decimal("0.00"))
        self.assertEqual(totals_free["total"], Decimal("130.00"))

    def test_add_update_remove_and_stock_validation(self):
        session = self.client.session
        cart = CartService(session)

        ok, _ = cart.add_item(self.bowl.pk, quantity=2)
        self.assertTrue(ok)
        self.assertEqual(cart.get_summary()["subtotal"], Decimal("100.00"))
        self.assertEqual(cart.get_summary()["total"], Decimal("109.95"))

        # Exceeds available stock (4)
        ok_exceed, msg = cart.add_item(self.bowl.pk, quantity=3)
        self.assertFalse(ok_exceed)
        self.assertIn("Only 4", msg)

        # Update to 3
        ok_upd, _ = cart.update_quantity(self.bowl.pk, quantity=3)
        self.assertTrue(ok_upd)
        self.assertEqual(cart.get_item_count(), 3)

        # Remove item
        self.assertTrue(cart.remove_item(self.bowl.pk))
        self.assertEqual(cart.get_item_count(), 0)

    def test_ajax_cart_flow(self):
        add_res = self.client.post(
            reverse("cart:add", args=[self.lamp.pk]),
            data=json.dumps({"quantity": 1}),
            content_type="application/json",
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )
        self.assertEqual(add_res.status_code, 200)
        payload = add_res.json()
        self.assertTrue(payload["ok"])
        self.assertEqual(payload["cart"]["subtotal"], "130.00")
        self.assertEqual(payload["cart"]["delivery_fee"], "0.00")

        rem_res = self.client.post(
            reverse("cart:remove", args=[self.lamp.pk]),
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )
        self.assertEqual(rem_res.status_code, 200)
        self.assertEqual(rem_res.json()["cart"]["item_count"], 0)
