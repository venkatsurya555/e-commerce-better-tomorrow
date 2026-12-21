"""Django Admin configuration for orders and order items."""
from django.contrib import admin

from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = (
        "product",
        "product_name_snapshot",
        "unit_price_snapshot",
        "quantity",
        "line_total",
    )
    can_delete = False


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        "order_id",
        "customer_name",
        "email",
        "total",
        "payment_method",
        "payment_status",
        "order_status",
        "created_at",
    )
    list_filter = ("order_status", "payment_method", "payment_status", "created_at")
    search_fields = ("order_id", "customer_name", "email", "phone", "city")
    readonly_fields = (
        "order_id",
        "subtotal",
        "delivery_fee",
        "total",
        "created_at",
    )
    inlines = [OrderItemInline]
