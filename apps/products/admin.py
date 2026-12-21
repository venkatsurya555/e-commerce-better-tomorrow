"""Django Admin configuration for products and categories."""
from django.contrib import admin
from django.utils.html import format_html

from .models import Category, Product


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "accent_swatch", "product_total", "created_at")
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name", "description")

    def accent_swatch(self, obj):
        return format_html(
            '<span style="display:inline-block;width:18px;height:18px;border-radius:50%;'
            'background:{};border:1px solid rgba(0,0,0,.15);vertical-align:middle;"></span> {}',
            obj.accent_color,
            obj.accent_color,
        )

    accent_swatch.short_description = "Accent"

    def product_total(self, obj):
        return obj.products.count()

    product_total.short_description = "Products"


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        "thumbnail",
        "name",
        "category",
        "price",
        "stock",
        "rating",
        "is_featured",
        "is_trending",
        "is_new_arrival",
        "is_bestseller",
    )
    list_filter = ("category", "is_featured", "is_trending", "is_new_arrival", "is_bestseller")
    list_editable = ("price", "stock", "is_featured", "is_trending")
    search_fields = ("name", "description", "category__name")
    prepopulated_fields = {"slug": ("name",)}
    readonly_fields = ("created_at", "updated_at")

    def thumbnail(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" style="width:42px;height:42px;object-fit:cover;border-radius:8px;" />',
                obj.image.url,
            )
        return "—"

    thumbnail.short_description = "Image"
