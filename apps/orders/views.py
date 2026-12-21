"""Views for checkout processing and order confirmation."""
from django.contrib import messages
from django.http import Http404
from django.shortcuts import redirect, render

from apps.cart.services import CartService

from .models import Order
from .services import OrderCreationError, create_order_from_items, get_order_by_id


def checkout(request):
    """Display checkout form and process submitted orders."""
    cart = CartService(request.session)
    cart_summary = cart.get_summary()

    if not cart_summary["items"] and request.method == "GET":
        messages.info(request, "Your bag is empty. Discover something lovely to get started.")
        return redirect("products:list")

    form_data = {
        "customer_name": "",
        "email": "",
        "phone": "",
        "delivery_address": "",
        "city": "",
        "state": "",
        "postal_code": "",
        "payment_method": Order.PaymentMethod.COD,
    }
    errors = {}

    if request.method == "POST":
        for key in form_data:
            form_data[key] = request.POST.get(key, "").strip()

        items_payload = [
            {"product_id": item["product_id"], "quantity": item["quantity"]}
            for item in cart_summary["items"]
        ]

        try:
            order = create_order_from_items(form_data, items_payload)
        except OrderCreationError as exc:
            errors = exc.field_errors
            messages.error(request, exc.message)
        else:
            cart.clear()
            return redirect("orders:confirmation", order_id=order.order_id)

    context = {
        "cart": cart_summary,
        "form_data": form_data,
        "errors": errors,
        "payment_choices": Order.PaymentMethod.choices,
    }
    return render(request, "orders/checkout.html", context)


def order_confirmation(request, order_id):
    """Display animated confirmation page for a placed order."""
    order = get_order_by_id(order_id)
    if not order:
        raise Http404("Order not found.")
    return render(request, "orders/confirmation.html", {"order": order})


def order_detail(request, order_id):
    """Display full human-readable order summary with purchased items and customer details."""
    order = get_order_by_id(order_id)
    if not order:
        raise Http404("Order not found.")

    items = list(order.items.all())
    item_count = sum(item.quantity for item in items)
    steps = [
        ("confirmed", "Confirmed", "check-circle-2"),
        ("preparing", "Preparing", "sparkles"),
        ("shipped", "Shipped", "truck"),
        ("delivered", "Delivered", "package-check"),
    ]
    step_keys = [key for key, _, _ in steps]
    active_index = step_keys.index(order.order_status) if order.order_status in step_keys else -1

    context = {
        "order": order,
        "items": items,
        "item_count": item_count,
        "status_steps": [
            {
                "key": key,
                "label": label,
                "icon": icon,
                "is_done": active_index >= idx,
                "is_current": active_index == idx,
            }
            for idx, (key, label, icon) in enumerate(steps)
        ],
    }
    return render(request, "orders/order_detail.html", context)
