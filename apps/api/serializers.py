"""DRF serializers for products, categories, and orders."""
from rest_framework import serializers

from apps.orders.models import Order, OrderItem
from apps.products.models import Category, Product


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ("id", "name", "slug", "description", "accent_color")


class ProductSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    image_url = serializers.SerializerMethodField()
    in_stock = serializers.BooleanField(read_only=True)
    discount_percentage = serializers.IntegerField(read_only=True)

    class Meta:
        model = Product
        fields = (
            "id",
            "name",
            "slug",
            "short_description",
            "description",
            "price",
            "compare_at_price",
            "discount_percentage",
            "category",
            "image_url",
            "stock",
            "in_stock",
            "rating",
            "review_count",
            "material_notes",
            "dimensions",
            "badge_label",
            "is_featured",
            "is_trending",
            "is_new_arrival",
            "is_bestseller",
            "created_at",
            "updated_at",
        )

    def get_image_url(self, obj):
        request = self.context.get("request")
        url = obj.image_url
        if request and url.startswith("/"):
            return request.build_absolute_uri(url)
        return url


class OrderItemCreateSerializer(serializers.Serializer):
    product_id = serializers.IntegerField(min_value=1)
    quantity = serializers.IntegerField(min_value=1, max_value=20)


class OrderCreateSerializer(serializers.Serializer):
    customer_name = serializers.CharField(max_length=140)
    email = serializers.EmailField()
    phone = serializers.CharField(max_length=30)
    delivery_address = serializers.CharField(max_length=280)
    city = serializers.CharField(max_length=100)
    state = serializers.CharField(max_length=100)
    postal_code = serializers.CharField(max_length=24)
    payment_method = serializers.ChoiceField(
        choices=Order.PaymentMethod.choices,
        default=Order.PaymentMethod.COD,
    )
    items = OrderItemCreateSerializer(many=True, allow_empty=False)


class OrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = (
            "product_id",
            "product_name_snapshot",
            "unit_price_snapshot",
            "quantity",
            "line_total",
        )


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    payment_method_display = serializers.CharField(source="get_payment_method_display", read_only=True)
    payment_status_display = serializers.CharField(source="get_payment_status_display", read_only=True)
    order_status_display = serializers.CharField(source="get_order_status_display", read_only=True)

    class Meta:
        model = Order
        fields = (
            "order_id",
            "customer_name",
            "email",
            "phone",
            "delivery_address",
            "city",
            "state",
            "postal_code",
            "subtotal",
            "delivery_fee",
            "total",
            "payment_method",
            "payment_method_display",
            "payment_status",
            "payment_status_display",
            "order_status",
            "order_status_display",
            "created_at",
            "items",
        )
