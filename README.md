# 🛍️ Storefront

A modern e-commerce platform built with **Django 6.0**, **Tailwind CSS**, **HTMX**, and **Alpine.js** — featuring a server-rendered architecture with dynamic, AJAX-driven interactions.

## ✨ Features

- **Product Catalog** — Browse products with pagination, filtering by collection/category/price, sorting, and full-text search
- **Product Detail** — View product info, images, inventory status, related products, and add to cart/wishlist
- **Shopping Cart** — Session-based cart for both anonymous and logged-in users; add, update, and remove items via HTMX
- **Checkout & Orders** — Streamlined checkout flow with order confirmation by UUID and full order history
- **Wishlist** — Session-based wishlist with toggle on product cards and a dedicated wishlist page
- **User Authentication** — Registration, login, profile management, and password change
- **Admin Panel** — Jazzmin-themed admin with import/export support for Products, Orders, and Collections
- **Tagging System** — Generic tagging via Django's ContentType framework (reusable across any model)
- **Likes System** — Generic liking with user association via ContentType
- **Responsive Design** — Fully mobile-responsive layout using Tailwind CSS utilities
- **Database Seeding** — Built-in management command to seed 1,000+ products, customers, and orders for testing

## 🧰 Tech Stack

| Layer | Technology |
|---|---|
| Backend | Django 6.0, Python 3 |
| Database | MySQL |
| Frontend | Tailwind CSS 3.4, HTMX 1.9, Alpine.js 3.13 |
| Icons | Font Awesome 6.5 |
| Admin | django-jazzmin, django-import-export |
| Tools | django-debug-toolbar, Faker |

## 🚀 Getting Started

### Prerequisites

- Python 3.x
- Node.js 16+
- MySQL

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/storefront.git
cd storefront

# Create and activate a virtual environment
python -m venv venv
source venv/bin/activate  # Linux/macOS
venv\Scripts\activate     # Windows

# Install Python dependencies
pip install django mysqlclient django-jazzmin django-debug-toolbar django-import-export faker Pillow

# Install Node.js dependencies
npm install

# Configure the database
# Edit storefront/settings.py to match your MySQL credentials

# Run migrations
python manage.py migrate

# (Optional) Seed the database with sample data
python manage.py seed_data

# Start the development server
python manage.py runserver
```

### Tailwind CSS

```bash
# Watch for CSS changes during development
npm run dev

# Build minified CSS for production
npm run build
```

### Default Admin Credentials

After running `seed_data`:
- **Username:** `admin`
- **Password:** `admin`

## 📁 Project Structure

```
storefront/
├── manage.py
├── package.json
├── tailwind.config.js
├── storefront/              # Django project configuration
│   ├── settings.py
│   ├── urls.py
│   └── context_processors.py
├── store/                   # Core e-commerce app
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   ├── admin.py
│   ├── management/commands/
│   │   └── seed_data.py     # Database seeder
│   └── migrations/
├── tags/                    # Generic tagging app
├── likes/                   # Generic liking app
├── playground/              # Experimental views
├── templates/               # Project-level templates
│   ├── base.html
│   ├── components/          # Reusable UI components
│   └── store/               # Store-specific templates
│       ├── partials/        # HTMX partials
│       └── auth/
└── static/
    └── css/
        ├── input.css        # Tailwind source
        └── output.css       # Compiled CSS
```

## 📜 Available Commands

| Command | Description |
|---|---|
| `python manage.py runserver` | Start the development server |
| `python manage.py seed_data` | Seed database with sample data |
| `python manage.py migrate` | Apply database migrations |
| `python manage.py makemigrations` | Create new migrations |
| `npm run dev` | Watch Tailwind CSS and recompile |
| `npm run build` | Build minified Tailwind CSS for production |
