# part6_challenges.py
# Part 6: Advanced Challenge Exercises (Q Objects & F Expressions)
# Run from the project root (with the venv active):
#     python part6_challenges.py
#
# The script resets the sample products to a known starting state every time it
# runs, so it is safe to run more than once.

import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "training_system.settings")
django.setup()

from decimal import Decimal
from django.db.models import Q, F, Case, When
from challenges.models import Category, Product


def header(text):
    print()
    print("=" * 70)
    print(text)
    print("=" * 70)


def show(products, label="  "):
    for p in products:
        print(f"{label}{p.name:<14} {p.category.name:<12} price={p.price:>9} "
              f"stock={p.stock_quantity:>3} reorder={p.reorder_level:>3} "
              f"promo={p.is_promotional!s:<5} status={p.status:<10} from={p.warehouse_country}")


# ---------------------------------------------------------------------
# Sample data (reset to the same starting values on every run)
# ---------------------------------------------------------------------
def reset_sample_data():
    Product.objects.all().delete()
    Category.objects.all().delete()
    electronics = Category.objects.create(name="Electronics")
    gadgets = Category.objects.create(name="Gadgets")
    furniture = Category.objects.create(name="Furniture")

    # name, category, price, max_allowed, stock, reorder, promo, status, country
    rows = [
        ("Laptop",     electronics, "25000.00", "30000.00",   5, 10, False, "NORMAL",     "Thailand"),
        ("Phone",      electronics,  "8000.00", "10000.00",  40, 10, False, "DISCOUNTED", "Vietnam"),
        ("Headphones", electronics, "12000.00", "15000.00",  12, 10, False, "NORMAL",     "China"),
        ("Smartwatch", gadgets,      "3000.00",  "3300.00",   8, 10, False, "DISCOUNTED", "China"),
        ("Desk Lamp",  gadgets,      "1000.00",  "1100.00",  50, 10, False, "NORMAL",     "Thailand"),
        ("Drone",      gadgets,      "5000.00",  "6000.00",  15, 10, True,  "NORMAL",     "Thailand"),
        ("Chair",      furniture,    "4000.00",  "5000.00",  15, 10, True,  "CLEARANCE",  "Thailand"),
        ("Desk",       furniture,    "9000.00", "10000.00",  25, 10, True,  "NORMAL",     "China"),
    ]
    for name, cat, price, cap, stock, reorder, promo, status, country in rows:
        Product.objects.create(
            name=name, category=cat, price=Decimal(price), max_allowed_price=Decimal(cap),
            stock_quantity=stock, reorder_level=reorder, is_promotional=promo,
            status=status, warehouse_country=country,
        )


reset_sample_data()

header("Sample products (starting state)")
show(Product.objects.select_related("category").order_by("id"))

# ---------------------------------------------------------------------
# Challenge 1: Advanced Conditional Search & Nested Logic (Q Objects)
#   (category 'Electronics' AND price > 10,000)
#   OR (status 'DISCOUNTED' AND warehouse country NOT 'China')
# ---------------------------------------------------------------------
header("Challenge 1: Q Objects (nested AND / OR / NOT)")

marketing_list = Product.objects.filter(
    (Q(category__name="Electronics") & Q(price__gt=10000))
    | (Q(status="DISCOUNTED") & ~Q(warehouse_country="China"))
).select_related("category")

show(marketing_list)
print("Count:", marketing_list.count())

# ---------------------------------------------------------------------
# Challenge 2: Dynamic Stock Threshold Alert (F Expression + Q Object)
#   stock <= reorder_level
#   OR (is_promotional AND stock < reorder_level * 2)
# ---------------------------------------------------------------------
header("Challenge 2: Stock Alert (F expression + Q object)")

stock_alerts = Product.objects.filter(
    Q(stock_quantity__lte=F("reorder_level"))
    | Q(is_promotional=True, stock_quantity__lt=F("reorder_level") * 2)
).select_related("category")

show(stock_alerts)
print("Count:", stock_alerts.count())

# ---------------------------------------------------------------------
# Challenge 3: Atomic Price Increase with Safety Ceiling (F + Case/When)
#   Gadgets +15 percent, but never above max_allowed_price. One SQL UPDATE.
# ---------------------------------------------------------------------
header("Challenge 3: Atomic price increase with ceiling (Case/When)")

print("Before:")
show(Product.objects.filter(category__name="Gadgets").select_related("category"))

new_price = F("price") * Decimal("1.15")
updated_rows = Product.objects.filter(category__name="Gadgets").update(
    price=Case(
        When(max_allowed_price__lt=new_price, then=F("max_allowed_price")),
        default=new_price,
    )
)
print(f"Rows updated in a single UPDATE statement: {updated_rows}")

print("After:")
show(Product.objects.filter(category__name="Gadgets").select_related("category"))

# ---------------------------------------------------------------------
# Challenge 4: Atomic Purchase Guard (race condition prevention)
#   The stock check is part of the UPDATE's WHERE clause, so the database
#   decides atomically. The number of rows updated tells us if it worked.
# ---------------------------------------------------------------------
header("Challenge 4: Atomic purchase guard")


def purchase(product_id, quantity):
    """Buy `quantity` units. Returns True if the purchase succeeded."""
    rows = Product.objects.filter(
        pk=product_id,
        stock_quantity__gte=quantity,          # guard condition inside SQL
    ).update(
        stock_quantity=F("stock_quantity") - quantity,
        total_sold=F("total_sold") + quantity,
        total_revenue=F("total_revenue") + F("price") * quantity,
    )
    return rows == 1


laptop = Product.objects.get(name="Laptop")
print(f"Laptop before: stock={laptop.stock_quantity}, sold={laptop.total_sold}, "
      f"revenue={laptop.total_revenue}, price={laptop.price}")

ok_small = purchase(laptop.pk, 2)
print("Buy 2  ->", "SUCCESS" if ok_small else "FAILED (not enough stock)")

ok_big = purchase(laptop.pk, 10)
print("Buy 10 ->", "SUCCESS" if ok_big else "FAILED (not enough stock)")

laptop.refresh_from_db()
print(f"Laptop after:  stock={laptop.stock_quantity}, sold={laptop.total_sold}, "
      f"revenue={laptop.total_revenue}")
print()
