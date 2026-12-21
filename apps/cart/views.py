"""Views for shopping cart page and instant AJAX cart endpoints."""
import json

from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_GET, require_POST

from .services import CartService


def _is_ajax(request) -> bool:
    return (
        request.headers.get("X-Requested-With") == "XMLHttpRequest"
        or "application/json" in request.headers.get("Accept", "")
        or request.content_type == "application/json"
    )


def _parse_payload(request) -> dict:
    if request.content_type == "application/json":
        try:
            return json.loads(request.body.decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            return {}
    return request.POST


def cart_detail(request):
    """Render full shopping cart page."""
    cart = CartService(request.session)
    context = {"cart": cart.get_summary()}
    return render(request, "cart/cart_detail.html", context)


@require_GET
def cart_summary_json(request):
    """Return current session cart as JSON for dynamic drawer rendering."""
    cart = CartService(request.session)
    return JsonResponse({"ok": True, "cart": cart.serialize_summary()})


@require_POST
def cart_add(request, product_id):
    """Add a product to the cart."""
    data = _parse_payload(request)
    quantity = data.get("quantity", 1)
    cart = CartService(request.session)
    ok, msg = cart.add_item(product_id, quantity=quantity)

    if _is_ajax(request):
        status_code = 200 if ok else 400
        return JsonResponse(
            {"ok": ok, "message": msg, "cart": cart.serialize_summary()},
            status=status_code,
        )

    if ok:
        messages.success(request, msg)
    else:
        messages.error(request, msg)
    return redirect(request.META.get("HTTP_REFERER") or "cart:detail")


@require_POST
def cart_update(request, product_id):
    """Update exact quantity of a cart item."""
    data = _parse_payload(request)
    quantity = data.get("quantity", 1)
    cart = CartService(request.session)
    ok, msg = cart.update_quantity(product_id, quantity=quantity)

    if _is_ajax(request):
        status_code = 200 if ok else 400
        return JsonResponse(
            {"ok": ok, "message": msg, "cart": cart.serialize_summary()},
            status=status_code,
        )

    if ok:
        messages.success(request, msg)
    else:
        messages.error(request, msg)
    return redirect("cart:detail")


@require_POST
def cart_remove(request, product_id):
    """Remove an item from the cart."""
    cart = CartService(request.session)
    removed = cart.remove_item(product_id)
    msg = "Item removed from your bag." if removed else "Item was not in your bag."

    if _is_ajax(request):
        return JsonResponse({"ok": removed, "message": msg, "cart": cart.serialize_summary()})

    if removed:
        messages.info(request, msg)
    return redirect("cart:detail")
