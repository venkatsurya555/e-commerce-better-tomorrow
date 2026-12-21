"""DRF views for products and orders REST API endpoints."""
from rest_framework import status
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from apps.orders.services import OrderCreationError, create_order_from_items, get_order_by_id
from apps.products.models import Product
from apps.products.services import filter_products

from .serializers import OrderCreateSerializer, OrderSerializer, ProductSerializer


class ProductListAPIView(APIView):
    """GET /api/products/ — list, filter, search, and sort products."""

    def get(self, request):
        category_slug = request.query_params.get("category", "")
        search_query = request.query_params.get("q", "")
        sort_by = request.query_params.get("sort", "featured")
        in_stock_only = request.query_params.get("in_stock") == "1"

        queryset = filter_products(
            category_slug=category_slug,
            search_query=search_query,
            sort_by=sort_by,
            in_stock_only=in_stock_only,
        )
        serializer = ProductSerializer(queryset, many=True, context={"request": request})
        return Response(
            {
                "ok": True,
                "count": len(serializer.data),
                "results": serializer.data,
            }
        )


class ProductDetailAPIView(APIView):
    """GET /api/products/<id>/ — retrieve full details for a single product."""

    def get(self, request, pk):
        product = Product.objects.select_related("category").filter(pk=pk).first()
        if not product:
            return Response(
                {"ok": False, "error": "Product not found."},
                status=status.HTTP_404_NOT_FOUND,
            )
        serializer = ProductSerializer(product, context={"request": request})
        return Response({"ok": True, "product": serializer.data})


class OrderCreateAPIView(APIView):
    """POST /api/orders/ — validate input, check stock, compute totals server-side, create order."""

    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "orders"

    def post(self, request):
        serializer = OrderCreateSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {
                    "ok": False,
                    "error": "Validation failed.",
                    "details": serializer.errors,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        validated = dict(serializer.validated_data)
        items = validated.pop("items")

        try:
            order = create_order_from_items(validated, items)
        except OrderCreationError as exc:
            return Response(
                {
                    "ok": False,
                    "error": exc.message,
                    "details": exc.field_errors,
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        output = OrderSerializer(order)
        return Response(
            {
                "ok": True,
                "message": "Order created successfully.",
                "order": output.data,
            },
            status=status.HTTP_201_CREATED,
        )


class OrderDetailAPIView(APIView):
    """GET /api/orders/<order_id>/ — retrieve placed order details by order_id."""

    def get(self, request, order_id):
        order = get_order_by_id(order_id)
        if not order:
            return Response(
                {"ok": False, "error": f"Order '{order_id}' was not found."},
                status=status.HTTP_404_NOT_FOUND,
            )
        serializer = OrderSerializer(order)
        return Response({"ok": True, "order": serializer.data})
