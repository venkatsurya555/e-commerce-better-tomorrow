"""Views for the editorial homepage and mock newsletter subscription."""
import json
import re

from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_POST

from apps.products.models import Product
from apps.products.services import get_categories_with_counts

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def home(request):
    """Render the POMELO editorial homepage."""
    all_products = list(Product.objects.select_related("category").all())
    categories = get_categories_with_counts()

    trending_products = [p for p in all_products if p.is_trending][:4]
    new_arrivals = [p for p in all_products if p.is_new_arrival][:6]
    bestsellers = [p for p in all_products if p.is_bestseller][:4]

    if len(trending_products) < 4:
        trending_products = all_products[:4]
    if len(new_arrivals) < 4:
        new_arrivals = sorted(all_products, key=lambda p: p.created_at, reverse=True)[:6]
    if len(bestsellers) < 4:
        bestsellers = sorted(all_products, key=lambda p: (p.rating, p.review_count), reverse=True)[:4]

    context = {
        "categories": categories,
        "trending_products": trending_products,
        "new_arrivals": new_arrivals,
        "bestsellers": bestsellers,
        "total_products": len(all_products),
    }
    return render(request, "core/home.html", context)


@require_POST
def newsletter_subscribe(request):
    """Mock newsletter signup with clean email validation."""
    if request.content_type == "application/json":
        try:
            payload = json.loads(request.body.decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            payload = {}
    else:
        payload = request.POST

    email = str(payload.get("email", "")).strip()
    if not email or not EMAIL_RE.match(email):
        return JsonResponse(
            {"ok": False, "message": "Please enter a valid email address."},
            status=400,
        )

    return JsonResponse(
        {
            "ok": True,
            "message": f"Welcome to POMELO, {email}! Your 10% welcome code is WARM10 (demo).",
        }
    )
