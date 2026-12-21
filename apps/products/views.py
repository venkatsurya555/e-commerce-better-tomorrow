"""Views for product listing and product detail pages."""
from django.shortcuts import get_object_or_404, render

from .models import Product
from .services import filter_products, get_categories_with_counts, get_related_products


def product_list(request):
    """Display filterable, searchable, sortable product catalog."""
    category_slug = request.GET.get("category", "").strip()
    search_query = request.GET.get("q", "").strip()
    sort_by = request.GET.get("sort", "featured").strip()
    in_stock_only = request.GET.get("in_stock") == "1"

    products = filter_products(
        category_slug=category_slug,
        search_query=search_query,
        sort_by=sort_by,
        in_stock_only=in_stock_only,
    )
    categories = get_categories_with_counts()
    active_category = next((cat for cat in categories if cat.slug == category_slug), None)

    context = {
        "products": products,
        "product_count": products.count(),
        "categories": categories,
        "active_category": active_category,
        "active_category_slug": category_slug,
        "search_query": search_query,
        "sort_by": sort_by,
        "in_stock_only": in_stock_only,
    }
    return render(request, "products/product_list.html", context)


def product_detail(request, slug):
    """Display full product detail view with gallery, stock status, and related items."""
    product = get_object_or_404(Product.objects.select_related("category"), slug=slug)
    related_products = get_related_products(product, limit=4)

    context = {
        "product": product,
        "related_products": related_products,
    }
    return render(request, "products/product_detail.html", context)
