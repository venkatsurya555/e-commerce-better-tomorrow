"""Management command to seed curated POMELO categories and 12 studio-photographed products."""
from decimal import Decimal
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand

from apps.products.models import Category, Product

CATEGORIES = [
    {
        "name": "Lighting",
        "slug": "lighting",
        "description": "Sculptural table lamps and warm glowing silhouettes crafted for cozy evenings.",
        "accent_color": "#E43D12",
    },
    {
        "name": "Ceramics",
        "slug": "ceramics",
        "description": "Hand-glazed stoneware vessels, espresso rituals, and playful serving pieces.",
        "accent_color": "#FFA2B6",
    },
    {
        "name": "Fragrance",
        "slug": "fragrance",
        "description": "Small-batch botanical soy candles and ceramic diffusers that warm the room.",
        "accent_color": "#EFB11D",
    },
    {
        "name": "Desk & Paper",
        "slug": "desk-paper",
        "description": "Elevated everyday studio tools, catchall trays, and framed retro-modern prints.",
        "accent_color": "#D6536D",
    },
    {
        "name": "Living & Textiles",
        "slug": "living-textiles",
        "description": "Plush merino throws and tactile boucle cushions designed to anchor bright spaces.",
        "accent_color": "#FFA2B6",
    },
]

PRODUCTS = [
    {
        "name": "Solis Mushroom Lamp",
        "slug": "solis-mushroom-lamp",
        "category_slug": "lighting",
        "short_description": "Glossy vermilion dome lamp casting a warm amber evening halo.",
        "description": (
            "Inspired by 1970s Italian lighting icons, the Solis Mushroom Lamp pairs a spun steel "
            "dome in our signature bold orange lacquer with a sculpted warm ivory pedestal. "
            "Equipped with a dimmer dial and warm LED bulb for effortless golden-hour ambiance."
        ),
        "price": Decimal("148.00"),
        "compare_at_price": Decimal("178.00"),
        "image_name": "products/solis_lamp.jpg",
        "stock": 18,
        "rating": Decimal("4.9"),
        "review_count": 84,
        "material_notes": "Powder-coated steel, matte ceramic base, woven fabric cord",
        "dimensions": "28 cm H × 24 cm Ø",
        "badge_label": "Bestseller",
        "is_featured": True,
        "is_trending": True,
        "is_new_arrival": False,
        "is_bestseller": True,
    },
    {
        "name": "Halo Pleated Desk Lamp",
        "slug": "halo-pleated-desk-lamp",
        "category_slug": "lighting",
        "short_description": "Mid-century marigold glass shade balanced on brushed brass.",
        "description": (
            "A sculptural desk companion built to brighten creative worktables and bedside corners. "
            "The pleated golden yellow shade softens harsh glare into a velvety warm pool of light, "
            "anchored by a weighted brushed brass stem."
        ),
        "price": Decimal("165.00"),
        "compare_at_price": None,
        "image_name": "products/halo_lamp.jpg",
        "stock": 9,
        "rating": Decimal("4.8"),
        "review_count": 41,
        "material_notes": "Pleated opal glass, brushed solid brass, inline rotary switch",
        "dimensions": "36 cm H × 22 cm Ø",
        "badge_label": "New Drop",
        "is_featured": True,
        "is_trending": False,
        "is_new_arrival": True,
        "is_bestseller": False,
    },
    {
        "name": "Blush Amphora Vase",
        "slug": "blush-amphora-vase",
        "category_slug": "ceramics",
        "short_description": "Matte blush stoneware vessel with sweeping twin loop handles.",
        "description": (
            "Wheel-thrown in small batches and finished in a velvety blush pink glaze, the Amphora Vase "
            "looks just as striking empty on a sunlit shelf as it does holding dried ranunculus or "
            "wild olive branches."
        ),
        "price": Decimal("74.00"),
        "compare_at_price": Decimal("88.00"),
        "image_name": "products/blush_vase.jpg",
        "stock": 22,
        "rating": Decimal("4.9"),
        "review_count": 63,
        "material_notes": "High-fire matte stoneware, waterproof clear interior glaze",
        "dimensions": "25 cm H × 16 cm W",
        "badge_label": "Trending",
        "is_featured": True,
        "is_trending": True,
        "is_new_arrival": False,
        "is_bestseller": True,
    },
    {
        "name": "Vermilion Espresso Duo",
        "slug": "vermilion-espresso-duo",
        "category_slug": "ceramics",
        "short_description": "Set of two glossy bold-orange ceramic cups and curved saucers.",
        "description": (
            "Elevate your morning ritual with two thick-walled stoneware espresso cups designed to keep "
            "crema rich and warm. Finished in high-gloss vermilion lacquer glaze with sculptural saucers "
            "that double as pastry rests."
        ),
        "price": Decimal("46.00"),
        "compare_at_price": None,
        "image_name": "products/vermilion_cups.jpg",
        "stock": 30,
        "rating": Decimal("4.8"),
        "review_count": 57,
        "material_notes": "Food-safe glazed stoneware, dishwasher & microwave safe",
        "dimensions": "90 ml capacity each",
        "badge_label": "New",
        "is_featured": False,
        "is_trending": True,
        "is_new_arrival": True,
        "is_bestseller": False,
    },
    {
        "name": "Petal Scallop Serve Bowl",
        "slug": "petal-scallop-serve-bowl",
        "category_slug": "ceramics",
        "short_description": "Hand-glazed rose pink centerpiece bowl with blush interior rim.",
        "description": (
            "A generous sculpted centerpiece inspired by blooming ranunculus petals. Hand-finished with "
            "a glossy rose exterior and delicate blush pink lip, it anchors dining tables with effortless "
            "citrus fruit displays or shared salads."
        ),
        "price": Decimal("88.00"),
        "compare_at_price": None,
        "image_name": "products/petal_bowl.jpg",
        "stock": 4,
        "rating": Decimal("4.7"),
        "review_count": 29,
        "material_notes": "Hand-formed ceramic, lead-free satin glaze",
        "dimensions": "11 cm H × 27 cm Ø",
        "badge_label": "Limited",
        "is_featured": True,
        "is_trending": False,
        "is_new_arrival": True,
        "is_bestseller": False,
    },
    {
        "name": "Neroli Ribbed Soy Candle",
        "slug": "neroli-ribbed-soy-candle",
        "category_slug": "fragrance",
        "short_description": "Sunlit citrus blossom, bergamot rind, and warm cedar notes.",
        "description": (
            "Hand-poured with 100% botanical soy wax inside a reusable fluted golden amber vessel topped "
            "with a brushed brass lid. Notes of crushed bitter orange leaf, neroli petal, and soft amber "
            "deliver up to 55 hours of clean, joyful burn time."
        ),
        "price": Decimal("52.00"),
        "compare_at_price": None,
        "image_name": "products/neroli_candle.jpg",
        "stock": 35,
        "rating": Decimal("4.9"),
        "review_count": 96,
        "material_notes": "Botanical soy wax, cotton braided wick, fluted amber glass",
        "dimensions": "240 g · 55 hr burn",
        "badge_label": "Bestseller",
        "is_featured": True,
        "is_trending": True,
        "is_new_arrival": False,
        "is_bestseller": True,
    },
    {
        "name": "Velvet Fig Reed Diffuser",
        "slug": "velvet-fig-reed-diffuser",
        "category_slug": "fragrance",
        "short_description": "Rounded rose ceramic diffuser infused with ripe fig and sandalwood.",
        "description": (
            "Continuous flame-free fragrance housed in a tactile rose-glazed porcelain bottle. Natural "
            "ebony rattan reeds gently disperse lush notes of green fig leaf, warm coconut milk, and "
            "soft cedarwood for 4+ months."
        ),
        "price": Decimal("64.00"),
        "compare_at_price": Decimal("76.00"),
        "image_name": "products/fig_diffuser.jpg",
        "stock": 20,
        "rating": Decimal("4.7"),
        "review_count": 38,
        "material_notes": "Glazed porcelain vessel, phthalate-free oil blend, 8 reeds",
        "dimensions": "180 ml · 16 cm H",
        "badge_label": "Save 16%",
        "is_featured": False,
        "is_trending": False,
        "is_new_arrival": True,
        "is_bestseller": False,
    },
    {
        "name": "Marigold Brass Fountain Pen",
        "slug": "marigold-brass-fountain-pen",
        "category_slug": "desk-paper",
        "short_description": "Weighted golden yellow lacquer pen with precision steel nib.",
        "description": (
            "Designed to slow down everyday note-taking. Balanced brass hardware wrapped in satin "
            "marigold enamel glides effortlessly across heavy cotton paper. Refillable with standard "
            "international ink cartridges or the included converter."
        ),
        "price": Decimal("58.00"),
        "compare_at_price": None,
        "image_name": "products/brass_pen.jpg",
        "stock": 16,
        "rating": Decimal("4.8"),
        "review_count": 33,
        "material_notes": "Lacquered solid brass, German fine nib, refill converter",
        "dimensions": "14 cm L · 38 g",
        "badge_label": "Studio Pick",
        "is_featured": False,
        "is_trending": False,
        "is_new_arrival": True,
        "is_bestseller": False,
    },
    {
        "name": "Pomelo Wavy Catchall Tray",
        "slug": "pomelo-wavy-catchall-tray",
        "category_slug": "desk-paper",
        "short_description": "Organic undulating ceramic tray for keys, jewelry, and desk odds.",
        "description": (
            "A sculptural splash of color for entry consoles and studio desks. Each undulating wave rim "
            "is slip-cast and finished in vibrant glossy orange-red glaze with cork pads underneath to "
            "protect delicate wood surfaces."
        ),
        "price": Decimal("44.00"),
        "compare_at_price": None,
        "image_name": "products/catchall_tray.jpg",
        "stock": 26,
        "rating": Decimal("4.8"),
        "review_count": 49,
        "material_notes": "Gloss-glazed ceramic, protective cork base",
        "dimensions": "21 cm × 16 cm × 2.5 cm",
        "badge_label": "Popular",
        "is_featured": True,
        "is_trending": False,
        "is_new_arrival": False,
        "is_bestseller": True,
    },
    {
        "name": "Sunburst Abstract Art Print",
        "slug": "sunburst-abstract-art-print",
        "category_slug": "desk-paper",
        "short_description": "Gallery giclée print in our signature five-color palette, oak framed.",
        "description": (
            "Printed on museum-grade 310 gsm archival cotton rag using vibrant pigment inks, our limited "
            "Sunburst composition balances bold orange arcs, rose geometry, blush circles, and golden "
            "sunlight tones inside a solid white oak frame."
        ),
        "price": Decimal("54.00"),
        "compare_at_price": Decimal("68.00"),
        "image_name": "products/sunburst_print.jpg",
        "stock": 0,
        "rating": Decimal("4.9"),
        "review_count": 52,
        "material_notes": "310 gsm archival cotton paper, solid oak frame, acrylic glass",
        "dimensions": "40 cm × 50 cm framed",
        "badge_label": "Sold Out",
        "is_featured": False,
        "is_trending": False,
        "is_new_arrival": False,
        "is_bestseller": False,
    },
    {
        "name": "Checker Merino Wool Throw",
        "slug": "checker-merino-wool-throw",
        "category_slug": "living-textiles",
        "short_description": "Plush woven checkerboard blanket in rose, blush, and warm ivory.",
        "description": (
            "Loom-woven from ethically sourced superfine merino wool, this oversized throw turns any "
            "minimalist sofa into an editorial centerpiece. Brushed for cloud-soft warmth with neatly "
            "finished rolled edges."
        ),
        "price": Decimal("135.00"),
        "compare_at_price": None,
        "image_name": "products/checks_throw.jpg",
        "stock": 11,
        "rating": Decimal("4.9"),
        "review_count": 71,
        "material_notes": "100% mulesing-free merino wool, dry clean recommended",
        "dimensions": "140 cm × 190 cm",
        "badge_label": "Bestseller",
        "is_featured": True,
        "is_trending": False,
        "is_new_arrival": False,
        "is_bestseller": True,
    },
    {
        "name": "Studio Tufted Arch Cushion",
        "slug": "studio-tufted-arch-cushion",
        "category_slug": "living-textiles",
        "short_description": "Tactile boucle throw pillow featuring bold orange & blush arches.",
        "description": (
            "Hand-tufted cotton boucle meets playful retro geometry. Backed with heavy warm ivory linen "
            "and a concealed brass zipper, complete with a plush feather-alternative recycled insert for "
            "instant loft."
        ),
        "price": Decimal("78.00"),
        "compare_at_price": Decimal("92.00"),
        "image_name": "products/tufted_cushion.jpg",
        "stock": 15,
        "rating": Decimal("4.8"),
        "review_count": 44,
        "material_notes": "Tufted cotton boucle front, heavy linen back, recycled insert",
        "dimensions": "48 cm × 48 cm",
        "badge_label": "New Drop",
        "is_featured": False,
        "is_trending": False,
        "is_new_arrival": True,
        "is_bestseller": False,
    },
]


class Command(BaseCommand):
    help = "Seed curated categories and 12 sample products into the database."

    def handle(self, *args, **options):
        media_root = Path(settings.MEDIA_ROOT)
        category_map = {}

        for cat_data in CATEGORIES:
            category, created = Category.objects.update_or_create(
                slug=cat_data["slug"],
                defaults={
                    "name": cat_data["name"],
                    "description": cat_data["description"],
                    "accent_color": cat_data["accent_color"],
                },
            )
            category_map[category.slug] = category
            action = "Created" if created else "Updated"
            self.stdout.write(f"  {action} category: {category.name}")

        for prod_data in PRODUCTS:
            category = category_map[prod_data["category_slug"]]
            image_rel = prod_data["image_name"]
            image_exists = (media_root / image_rel).exists()

            defaults = {
                "name": prod_data["name"],
                "category": category,
                "short_description": prod_data["short_description"],
                "description": prod_data["description"],
                "price": prod_data["price"],
                "compare_at_price": prod_data["compare_at_price"],
                "stock": prod_data["stock"],
                "rating": prod_data["rating"],
                "review_count": prod_data["review_count"],
                "material_notes": prod_data["material_notes"],
                "dimensions": prod_data["dimensions"],
                "badge_label": prod_data["badge_label"],
                "is_featured": prod_data["is_featured"],
                "is_trending": prod_data["is_trending"],
                "is_new_arrival": prod_data["is_new_arrival"],
                "is_bestseller": prod_data["is_bestseller"],
            }
            if image_exists:
                defaults["image"] = image_rel

            product, created = Product.objects.update_or_create(
                slug=prod_data["slug"],
                defaults=defaults,
            )
            action = "Created" if created else "Updated"
            self.stdout.write(f"  {action} product: {product.name} (${product.price})")

        self.stdout.write(
            self.style.SUCCESS(
                f"Done! Seeded {len(CATEGORIES)} categories and {len(PRODUCTS)} products."
            )
        )
