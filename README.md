# POMELO — Modern Objects & Playful Living

A portfolio-ready, commercial-grade **Python / Django full-stack e-commerce web application** crafted with an editorial modern-retro design system, exact five-color brand palette, smooth GSAP + ScrollTrigger animations, session-backed cart, atomic checkout, and Django REST Framework APIs.

---

## Official Brand Color Palette

| Color Name | Hex | Application |
|---|---|---|
| **Bold Orange** | `#E43D12` | Primary CTAs, highlights, active filters, hero accents |
| **Rose Pink** | `#D6536D` | Announcement bar, accent sections, footer |
| **Blush Pink** | `#FFA2B6` | Soft card surfaces, newsletter card, decorative shapes |
| **Golden Yellow** | `#EFB11D` | Promotional ticker, discount badges, star ratings |
| **Warm Ivory** | `#EBE9E1` | Primary website background and seamless studio photography |

Typography pairs **Space Grotesk** (display & UI), **Playfair Display** (italic editorial accents), and **DM Sans** (readable body copy) with **Lucide Icons**.

---

## Tech Stack

- **Backend:** Python 3.13, Django 6, Django REST Framework
- **Database:** SQLite (default) with environment-ready PostgreSQL configuration
- **Frontend:** Semantic HTML5, Vanilla CSS3 (custom design tokens, zero Bootstrap), Vanilla JS, Django Templates
- **Motion:** GSAP 3, ScrollTrigger, CSS Keyframe Animations, reduced-motion accessibility
- **Testing:** Django TestCase, DRF APITestCase, Pytest & Pytest-Django
- **Images:** Art-directed studio photography stored locally in `media/products/` and `static/images/`

---

## Project Structure

```text
student-ecommerce/
├── manage.py
├── config/                  # Settings (env-ready), root URLs, WSGI/ASGI
├── apps/
│   ├── core/                # Homepage, global context processor, newsletter mock API
│   ├── products/            # Category & Product models, filtering service, admin, seed command
│   ├── cart/                # Session-backed CartService, calculations, AJAX + HTML views
│   ├── orders/              # Order & OrderItem models, atomic checkout service, confirmation
│   └── api/                 # DRF serializers, views, throttling, consistent error handler
├── templates/               # Base layout, reusable product card, all page templates
├── static/
│   ├── css/                 # style.css, animations.css, responsive.css
│   ├── js/                  # main.js, cart.js, animations.js, checkout.js
│   └── images/              # Hero & editorial storytelling assets
├── media/products/          # 12 cohesive studio product images
├── requirements.txt
├── pytest.ini
├── .env.example
└── .gitignore
```

---

## Quick Start (Windows PowerShell)

```powershell
cd student-ecommerce

# 1. Activate the virtual environment
.\.venv\Scripts\Activate.ps1

# 2. (Optional) Copy .env.example to .env and customize secrets
Copy-Item .env.example .env

# 3. Apply database migrations & seed 5 categories + 12 products
python manage.py migrate
python manage.py seed_products

# 4. (Optional) Create an admin superuser for /admin/
python manage.py createsuperuser

# 5. Start the Django development server
python manage.py runserver
```

Visit **http://127.0.0.1:8000/** in your browser.  
Admin panel: **http://127.0.0.1:8000/admin/**

---

## REST API Reference

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/products/` | List products (supports `?category=`, `?q=`, `?sort=`, `?in_stock=1`) |
| `GET` | `/api/products/<id>/` | Retrieve full details for a single product |
| `POST` | `/api/orders/` | Validate input, verify stock, calculate totals server-side, create order |
| `GET` | `/api/orders/<order_id>/` | Retrieve placed order snapshot and items |

### Sample `POST /api/orders/` Payload

```json
{
  "customer_name": "Elena Rostova",
  "email": "elena@example.com",
  "phone": "+1 555 890 1234",
  "delivery_address": "77 Studio Plaza",
  "city": "Brooklyn",
  "state": "NY",
  "postal_code": "11201",
  "payment_method": "cod",
  "items": [
    { "product_id": 1, "quantity": 1 }
  ]
}
```

> **Security Note:** The server always computes `subtotal`, `delivery_fee`, and `total` strictly from database product prices inside a `transaction.atomic()` block with `select_for_update()`. Client-submitted prices are never trusted.

---

## Running Tests

```powershell
python manage.py check
pytest
```

Or using Django's built-in test runner:

```powershell
python manage.py test
```

---

## PostgreSQL Migration

1. Install PostgreSQL driver: `pip install psycopg[binary]`
2. Set environment variables in `.env`:
   ```env
   DB_ENGINE=postgresql
   DB_NAME=pomelo_db
   DB_USER=postgres
   DB_PASSWORD=your_password
   DB_HOST=127.0.0.1
   DB_PORT=5432
   ```
3. Run `python manage.py migrate` and `python manage.py seed_products`.

---

## Future Enhancements

- Customer accounts & order history dashboard
- Real payment gateway integration (Stripe / Razorpay) with webhook verification
- Server-persisted wishlists & email notifications
- Product reviews & multi-angle gallery management in Django Admin
- Production deployment with Gunicorn, WhiteNoise, and PostgreSQL
