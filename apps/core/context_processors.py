"""Global template context processor for navigation, brand rules, and cart count."""
from django.conf import settings

from apps.cart.services import CartService
from apps.products.models import Category


def store_context(request):
    cart_service = CartService(request.session)
    return {
        "store_name": settings.STORE_NAME,
        "nav_categories": Category.objects.order_by("name")[:6],
        "cart_item_count": cart_service.get_item_count(),
        "free_shipping_threshold": settings.FREE_SHIPPING_THRESHOLD,
        "standard_delivery_fee": settings.STANDARD_DELIVERY_FEE,
    }
