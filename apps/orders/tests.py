"""Unit and end-to-end tests for checkout validation, order creation, and persistence."""
from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from apps.products.models import Category, Product

from .models import Order
from .services import (
    OrderCreationError,
    create_order_from_items,
    generate_order_id,
    validate_checkout_data,
)


class OrdersTests(TestCase):
    def setUp(self):
        self.cat = Category.objects.create(name="Fragrance", slug="fragrance")
        self.candle = Product.objects.create(
            name="Neroli Candle",
            description="Citrus soy candle",
            price=Decimal("52.00"),
            category=self.cat,
            stock=5,
        )
        self.valid_customer = {
            "customer_name": "Maya Lin",
            "email": "maya@example.com",
            "phone": "+1 555 202 3030",
            "delivery_address": "18 Sunlit Way",
            "city": "Portland",
            "state": "OR",
            "postal_code": "97205",
            "payment_method": "demo_online",
        }

    def test_generate_unique_order_id_format(self):
        oid1 = generate_order_id()
        oid2 = generate_order_id()
        self.assertTrue(oid1.startswith("PML-"))
        self.assertNotEqual(oid1, oid2)

    def test_checkout_validation_errors(self):
        _, errors = validate_checkout_data({"email": "bad", "phone": "12"})
        self.assertIn("customer_name", errors)
        self.assertIn("email", errors)
        self.assertIn("phone", errors)
        self.assertIn("delivery_address", errors)

    def test_order_creation_uses_server_prices_and_decrements_stock(self):
        # Even if someone tried passing bogus price keys, backend ignores them
        order = create_order_from_items(
            self.valid_customer,
            [{"product_id": self.candle.pk, "quantity": 2, "price": "0.01"}],
        )
        self.candle.refresh_from_db()
        self.assertEqual(self.candle.stock, 3)
        self.assertEqual(order.subtotal, Decimal("104.00"))
        self.assertEqual(order.delivery_fee, Decimal("9.95"))
        self.assertEqual(order.total, Decimal("113.95"))
        self.assertEqual(order.payment_status, Order.PaymentStatus.PAID_DEMO)
        self.assertEqual(order.items.count(), 1)
        self.assertEqual(order.items.first().product_name_snapshot, "Neroli Candle")

    def test_order_creation_rejects_insufficient_stock(self):
        with self.assertRaises(OrderCreationError):
            create_order_from_items(
                self.valid_customer,
                [{"product_id": self.candle.pk, "quantity": 99}],
            )
        self.candle.refresh_from_db()
        self.assertEqual(self.candle.stock, 5)

    def test_complete_customer_journey_through_views(self):
        # 1. Add to cart
        self.client.post(reverse("cart:add", args=[self.candle.pk]), {"quantity": 3})
        # 2. View cart
        cart_res = self.client.get(reverse("cart:detail"))
        self.assertEqual(cart_res.status_code, 200)
        self.assertContains(cart_res, "156.00")
        # 3. Checkout POST
        checkout_res = self.client.post(reverse("orders:checkout"), self.valid_customer)
        self.assertEqual(checkout_res.status_code, 302)
        # 4. Follow redirect to confirmation page
        order = Order.objects.first()
        self.assertIsNotNone(order)
        confirm_res = self.client.get(checkout_res.url)
        self.assertEqual(confirm_res.status_code, 200)
        self.assertContains(confirm_res, order.order_id)
        self.assertContains(confirm_res, "156.00")
        self.assertContains(confirm_res, "FREE")
        # 5. Cart should now be empty
        self.assertEqual(self.client.get(reverse("cart:summary")).json()["cart"]["item_count"], 0)
        # 6. Order confirmation links to the styled Order Details page
        self.assertContains(confirm_res, reverse("orders:detail", args=[order.order_id]))
        self.assertContains(confirm_res, "View Order Details")
        # 7. Styled Order Details page renders purchased items & customer details
        detail_res = self.client.get(reverse("orders:detail", args=[order.order_id]))
        self.assertEqual(detail_res.status_code, 200)
        self.assertContains(detail_res, "Maya Lin")
        self.assertContains(detail_res, "maya@example.com")
        self.assertContains(detail_res, "18 Sunlit Way")
        self.assertContains(detail_res, "Neroli Candle")
        self.assertContains(detail_res, "156.00")
        # 8. Invalid order ID returns 404
        missing_res = self.client.get(reverse("orders:detail", args=["PML-MISSING-000"]))
        self.assertEqual(missing_res.status_code, 404)
