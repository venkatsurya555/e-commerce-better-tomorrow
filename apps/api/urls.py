from django.urls import path

from . import views

app_name = "api"

urlpatterns = [
    path("products/", views.ProductListAPIView.as_view(), name="product-list"),
    path("products/<int:pk>/", views.ProductDetailAPIView.as_view(), name="product-detail"),
    path("orders/", views.OrderCreateAPIView.as_view(), name="order-create"),
    path("orders/<str:order_id>/", views.OrderDetailAPIView.as_view(), name="order-detail"),
]
