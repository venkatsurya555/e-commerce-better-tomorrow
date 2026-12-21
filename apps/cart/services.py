"""Session-backed shopping cart business logic and server-side calculations."""
from decimal import ROUND_HALF_UP, Decimal

from django.conf import settings

from apps.products.models import Product
from apps.products.services import validate_product_stock

TWO_PLACES = Decimal("0.01")


def _quantize(value: Decimal) -> Decimal:
    return value.quantize(TWO_PLACES, rounding=ROUND_HALF_UP)


def calculate_delivery_fee(subtotal: Decimal) -> Decimal:
    """Calculate delivery fee from subtotal using store settings."""
    if subtotal <= Decimal("0.00"):
        return Decimal("0.00")
    if subtotal >= settings.FREE_SHIPPING_THRESHOLD:
        return Decimal("0.00")
    return _quantize(settings.STANDARD_DELIVERY_FEE)


def calculate_order_totals(subtotal: Decimal) -> dict:
    """Return consistent subtotal, delivery fee, and final total."""
    subtotal = _quantize(Decimal(subtotal))
    delivery_fee = calculate_delivery_fee(subtotal)
    total = _quantize(subtotal + delivery_fee)
    remaining_for_free = max(
        Decimal("0.00"),
        _quantize(settings.FREE_SHIPPING_THRESHOLD - subtotal),
    )
    free_shipping_progress = (
        100
        if subtotal >= settings.FREE_SHIPPING_THRESHOLD
        else int(min(100, (subtotal / settings.FREE_SHIPPING_THRESHOLD) * 100))
    )
    return {
        "subtotal": subtotal,
        "delivery_fee": delivery_fee,
        "total": total,
        "free_shipping_threshold": settings.FREE_SHIPPING_THRESHOLD,
        "remaining_for_free": remaining_for_free,
        "free_shipping_progress": free_shipping_progress,
    }


class CartService:
    """Manages session-persisted cart items using live database prices."""

    def __init__(self, session):
        self.session = session
        cart = self.session.get(settings.CART_SESSION_ID)
        if not isinstance(cart, dict):
            cart = {}
            self.session[settings.CART_SESSION_ID] = cart
        self.cart = cart

    def _save(self):
        self.session[settings.CART_SESSION_ID] = self.cart
        self.session.modified = True

    def add_item(self, product_id: int, quantity: int = 1, override: bool = False) -> tuple[bool, str]:
        """Add a product or update its quantity in the cart with stock validation."""
        try:
            quantity = int(quantity)
        except (TypeError, ValueError):
            return False, "Please enter a valid quantity."

        if quantity <= 0:
            return False, "Quantity must be at least 1."

        if quantity > settings.MAX_ITEM_QUANTITY:
            return False, f"Maximum {settings.MAX_ITEM_QUANTITY} units per item allowed."

        try:
            product = Product.objects.get(pk=product_id)
        except Product.DoesNotExist:
            return False, "Product not found."

        key = str(product.pk)
        current_qty = self.cart.get(key, {}).get("quantity", 0)
        target_qty = quantity if override else current_qty + quantity

        if target_qty > settings.MAX_ITEM_QUANTITY:
            target_qty = settings.MAX_ITEM_QUANTITY

        is_valid, error_msg = validate_product_stock(product, target_qty)
        if not is_valid:
            return False, error_msg

        self.cart[key] = {"quantity": target_qty}
        self._save()
        return True, f"Added {product.name} to your bag."

    def update_quantity(self, product_id: int, quantity: int) -> tuple[bool, str]:
        """Set exact quantity for a product; removes item when quantity <= 0."""
        try:
            quantity = int(quantity)
        except (TypeError, ValueError):
            return False, "Please enter a valid quantity."

        key = str(product_id)
        if key not in self.cart:
            return False, "Item is not in your bag."

        if quantity <= 0:
            self.remove_item(product_id)
            return True, "Item removed from your bag."

        return self.add_item(product_id, quantity=quantity, override=True)

    def remove_item(self, product_id: int) -> bool:
        """Remove a product from the cart."""
        key = str(product_id)
        if key in self.cart:
            del self.cart[key]
            self._save()
            return True
        return False

    def clear(self):
        """Empty the cart completely."""
        self.cart = {}
        self.session[settings.CART_SESSION_ID] = self.cart
        self.session.modified = True

    def get_item_count(self) -> int:
        """Return total unit count in cart."""
        return sum(int(item.get("quantity", 0)) for item in self.cart.values())

    def get_summary(self) -> dict:
        """Build complete cart state hydrated strictly from database prices."""
        product_ids = [int(pid) for pid in self.cart.keys() if str(pid).isdigit()]
        products = Product.objects.select_related("category").filter(pk__in=product_ids)
        product_map = {str(p.pk): p for p in products}

        items = []
        subtotal = Decimal("0.00")
        dirty = False

        for key in list(self.cart.keys()):
            product = product_map.get(key)
            if not product:
                del self.cart[key]
                dirty = True
                continue

            quantity = int(self.cart[key].get("quantity", 0))
            if quantity <= 0:
                del self.cart[key]
                dirty = True
                continue

            line_total = _quantize(product.price * quantity)
            subtotal += line_total
            items.append(
                {
                    "product": product,
                    "product_id": product.pk,
                    "name": product.name,
                    "slug": product.slug,
                    "category_name": product.category.name,
                    "image_url": product.image_url,
                    "unit_price": _quantize(product.price),
                    "quantity": quantity,
                    "stock": product.stock,
                    "line_total": line_total,
                    "url": product.get_absolute_url(),
                }
            )

        if dirty:
            self._save()

        totals = calculate_order_totals(subtotal)
        return {
            "items": items,
            "item_count": sum(item["quantity"] for item in items),
            **totals,
        }

    def serialize_summary(self) -> dict:
        """Return JSON-serializable cart summary for AJAX drawer & UI updates."""
        summary = self.get_summary()
        return {
            "items": [
                {
                    "product_id": item["product_id"],
                    "name": item["name"],
                    "slug": item["slug"],
                    "category_name": item["category_name"],
                    "image_url": item["image_url"],
                    "unit_price": f"{item['unit_price']:.2f}",
                    "quantity": item["quantity"],
                    "stock": item["stock"],
                    "line_total": f"{item['line_total']:.2f}",
                    "url": item["url"],
                }
                for item in summary["items"]
            ],
            "item_count": summary["item_count"],
            "subtotal": f"{summary['subtotal']:.2f}",
            "delivery_fee": f"{summary['delivery_fee']:.2f}",
            "total": f"{summary['total']:.2f}",
            "free_shipping_threshold": f"{summary['free_shipping_threshold']:.2f}",
            "remaining_for_free": f"{summary['remaining_for_free']:.2f}",
            "free_shipping_progress": summary["free_shipping_progress"],
        }
