"""Reusable business logic and queries for catalog products."""
from django.db.models import Count, Q, QuerySet

from .models import Category, Product

ALLOWED_SORTS = {
    "featured": ("-is_featured", "-rating", "name"),
    "price_asc": ("price", "name"),
    "price_desc": ("-price", "name"),
    "newest": ("-created_at", "name"),
    "rating": ("-rating", "-review_count"),
}


def get_categories_with_counts() -> QuerySet:
    """Return all categories annotated with product counts."""
    return Category.objects.annotate(product_count=Count("products")).order_by("name")


def filter_products(
    *,
    category_slug: str = "",
    search_query: str = "",
    sort_by: str = "featured",
    in_stock_only: bool = False,
) -> QuerySet:
    """Return a filtered, sorted product queryset."""
    queryset = Product.objects.select_related("category").all()

    if category_slug:
        queryset = queryset.filter(category__slug=category_slug.strip())

    if search_query:
        query = search_query.strip()
        queryset = queryset.filter(
            Q(name__icontains=query)
            | Q(description__icontains=query)
            | Q(short_description__icontains=query)
            | Q(category__name__icontains=query)
        )

    if in_stock_only:
        queryset = queryset.filter(stock__gt=0)

    order_fields = ALLOWED_SORTS.get(sort_by, ALLOWED_SORTS["featured"])
    return queryset.order_by(*order_fields)


def get_related_products(product: Product, limit: int = 4) -> QuerySet:
    """Return related products prioritizing the same category."""
    same_category = (
        Product.objects.select_related("category")
        .filter(category=product.category)
        .exclude(pk=product.pk)
        .order_by("-rating", "-is_featured")
    )
    results = list(same_category[:limit])
    if len(results) < limit:
        exclude_ids = [product.pk, *[item.pk for item in results]]
        extras = (
            Product.objects.select_related("category")
            .exclude(pk__in=exclude_ids)
            .order_by("-is_bestseller", "-rating")[: limit - len(results)]
        )
        results.extend(list(extras))
    return results


def validate_product_stock(product: Product, quantity: int) -> tuple[bool, str]:
    """Validate whether requested quantity is available for a product."""
    if quantity <= 0:
        return False, "Quantity must be at least 1."
    if product.stock <= 0:
        return False, f"Sorry, {product.name} is currently out of stock."
    if quantity > product.stock:
        return False, f"Only {product.stock} unit(s) of {product.name} left in stock."
    return True, ""
