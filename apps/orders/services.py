"""Reusable checkout validation and atomic order creation services."""
import re
import secrets
from decimal import ROUND_HALF_UP, Decimal

from django.db import transaction
from django.utils import timezone

from apps.cart.services import calculate_order_totals
from apps.products.models import Product
from apps.products.services import validate_product_stock

from .models import Order, OrderItem

TWO_PLACES = Decimal("0.01")
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
PHONE_RE = re.compile(r"^[0-9+\-()\s]{7,25}$")
POSTAL_RE = re.compile(r"^[A-Za-z0-9\-\s]{3,12}$")


class OrderCreationError(Exception):
    """Raised when checkout validation or stock reservation fails."""

    def __init__(self, message: str, field_errors: dict | None = None):
        super().__init__(message)
        self.message = message
        self.field_errors = field_errors or {}


def generate_order_id() -> str:
    """Generate a unique, human-readable order identifier."""
    stamp = timezone.now().strftime("%Y%m%d")
    for _ in range(10):
        token = secrets.token_hex(3).upper()
        candidate = f"PML-{stamp}-{token}"
        if not Order.objects.filter(order_id=candidate).exists():
            return candidate
    return f"PML-{stamp}-{secrets.token_hex(5).upper()}"


def validate_checkout_data(data: dict) -> tuple[dict, dict]:
    """Validate checkout fields and return (cleaned_data, field_errors)."""
    cleaned = {}
    errors = {}

    required_fields = {
        "customer_name": ("Full name", 2),
        "email": ("Email address", 5),
        "phone": ("Phone number", 7),
        "delivery_address": ("House / building address", 5),
        "city": ("City", 2),
        "state": ("State / region", 2),
        "postal_code": ("Postal code", 3),
    }

    for field, (label, min_len) in required_fields.items():
        value = str(data.get(field, "")).strip()
        if not value:
            errors[field] = f"{label} is required."
        elif len(value) < min_len:
            errors[field] = f"Please enter a valid {label.lower()}."
        cleaned[field] = value

    if "email" not in errors and not EMAIL_RE.match(cleaned["email"]):
        errors["email"] = "Please enter a valid email address."

    if "phone" not in errors and not PHONE_RE.match(cleaned["phone"]):
        errors["phone"] = "Please enter a valid phone number."

    if "postal_code" not in errors and not POSTAL_RE.match(cleaned["postal_code"]):
        errors["postal_code"] = "Please enter a valid postal code."

    payment_method = str(data.get("payment_method", Order.PaymentMethod.COD)).strip()
    valid_methods = {Order.PaymentMethod.COD, Order.PaymentMethod.DEMO_ONLINE}
    if payment_method not in valid_methods:
        errors["payment_method"] = "Please select a valid payment method."
    cleaned["payment_method"] = payment_method

    return cleaned, errors


def create_order_from_items(customer_data: dict, items: list[dict]) -> Order:
    """
    Atomically validate stock, compute server-side totals, create Order + OrderItems,
    and decrement product inventory.

    Each item in `items` must be a dict with keys: {"product_id": int, "quantity": int}.
    """
    cleaned, errors = validate_checkout_data(customer_data)
    if errors:
        raise OrderCreationError("Please check your checkout details.", field_errors=errors)

    if not items:
        raise OrderCreationError("Your bag is empty. Add at least one product to place an order.")

    # Aggregate duplicate product IDs cleanly
    requested_quantities: dict[int, int] = {}
    for entry in items:
        try:
            pid = int(entry.get("product_id"))
            qty = int(entry.get("quantity"))
        except (TypeError, ValueError) as exc:
            raise OrderCreationError("Invalid product or quantity submitted.") from exc
        if qty <= 0:
            raise OrderCreationError("Item quantities must be at least 1.")
        requested_quantities[pid] = requested_quantities.get(pid, 0) + qty

    with transaction.atomic():
        locked_products = {
            product.pk: product
            for product in Product.objects.select_for_update().filter(pk__in=requested_quantities.keys())
        }

        missing = [pid for pid in requested_quantities if pid not in locked_products]
        if missing:
            raise OrderCreationError("One or more products in your bag are no longer available.")

        subtotal = Decimal("0.00")
        prepared_items = []

        for pid, qty in requested_quantities.items():
            product = locked_products[pid]
            is_valid, error_msg = validate_product_stock(product, qty)
            if not is_valid:
                raise OrderCreationError(error_msg)

            unit_price = product.price.quantize(TWO_PLACES, rounding=ROUND_HALF_UP)
            line_total = (unit_price * qty).quantize(TWO_PLACES, rounding=ROUND_HALF_UP)
            subtotal += line_total
            prepared_items.append((product, qty, unit_price, line_total))

        totals = calculate_order_totals(subtotal)
        payment_status = (
            Order.PaymentStatus.PAID_DEMO
            if cleaned["payment_method"] == Order.PaymentMethod.DEMO_ONLINE
            else Order.PaymentStatus.PENDING
        )

        order = Order.objects.create(
            order_id=generate_order_id(),
            customer_name=cleaned["customer_name"],
            email=cleaned["email"],
            phone=cleaned["phone"],
            delivery_address=cleaned["delivery_address"],
            city=cleaned["city"],
            state=cleaned["state"],
            postal_code=cleaned["postal_code"],
            subtotal=totals["subtotal"],
            delivery_fee=totals["delivery_fee"],
            total=totals["total"],
            payment_method=cleaned["payment_method"],
            payment_status=payment_status,
            order_status=Order.OrderStatus.CONFIRMED,
        )

        for product, qty, unit_price, line_total in prepared_items:
            OrderItem.objects.create(
                order=order,
                product=product,
                product_name_snapshot=product.name,
                unit_price_snapshot=unit_price,
                quantity=qty,
                line_total=line_total,
            )
            product.stock -= qty
            product.save(update_fields=["stock", "updated_at"])

    return order


def get_order_by_id(order_id: str) -> Order | None:
    """Retrieve an order and its line items by unique order_id."""
    return (
        Order.objects.prefetch_related("items", "items__product")
        .filter(order_id=order_id.strip())
        .first()
    )
